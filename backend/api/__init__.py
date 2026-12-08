import os

from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from redis import StrictRedis
from prometheus_flask_exporter import PrometheusMetrics
from sqlalchemy import text


db = SQLAlchemy()

# Redis 连接对象（连接失败时降级为 None）
redis_store = None


def create_app(config_name='dev'):
    from .config import config_dict

    app = Flask(__name__)
    config = config_dict.get(config_name, config_dict['dev'])
    app.config.from_object(config)

    # 配置类在模块导入时只加载一次；测试和 CI 会切换环境变量，
    # 因此这里在创建应用时重新读取最关键的外部配置。
    if config_name == 'pro':
        app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY')
        app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL')
    else:
        if os.environ.get('SECRET_KEY'):
            app.config['SECRET_KEY'] = os.environ['SECRET_KEY']
        if os.environ.get('DATABASE_URL'):
            app.config['SQLALCHEMY_DATABASE_URI'] = os.environ['DATABASE_URL']

    app.config['REDIS_ENABLED'] = (
        os.environ.get('REDIS_ENABLED', str(app.config['REDIS_ENABLED']))
        .strip()
        .lower()
        in {'1', 'true', 'yes', 'on'}
    )

    if config_name == 'pro':
        missing = [
            name
            for name in ('SECRET_KEY', 'SQLALCHEMY_DATABASE_URI')
            if not app.config.get(name)
        ]
        if missing:
            raise RuntimeError(
                'Production configuration is missing: ' + ', '.join(missing)
            )

        database_uri = app.config['SQLALCHEMY_DATABASE_URI']
        if not database_uri.startswith(('mysql', 'postgresql')):
            raise RuntimeError(
                'Production DATABASE_URL must point to MySQL or PostgreSQL'
            )

    # 绑定数据库
    db.init_app(app)

    # 前后端分离时只放行明确配置的来源。
    CORS(
        app,
        supports_credentials=True,
        origins=app.config['CORS_ORIGINS'],
    )

    # Prometheus 指标（自动暴露 /metrics，含各接口请求量/延迟）
    PrometheusMetrics(app)

    # 连接 Redis（失败降级，不崩）
    global redis_store
    redis_store = None
    if app.config.get('REDIS_ENABLED', True):
        try:
            redis_store = StrictRedis(
                host=app.config['REDIS_HOST'],
                port=app.config['REDIS_PORT'],
                password=app.config['REDIS_PASSWORD'],
                decode_responses=True,
                socket_connect_timeout=2,
                socket_timeout=2,
            )
            redis_store.ping()
            app.logger.info('Redis connected')
        except Exception as exc:
            app.logger.warning(
                'Redis unavailable; captcha and token revocation use '
                'the in-process fallback: %s',
                exc,
            )
            redis_store = None

    # 注册蓝图（延迟导入，避免循环导入）
    from .auth import auth_bp
    from .article import article_bp
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(article_bp, url_prefix='/api/articles')

    @app.get('/healthz')
    def healthz():
        """Liveness 检查：进程能够处理 HTTP 请求即可。"""
        return jsonify({'status': 'ok'})

    @app.get('/readyz')
    def readyz():
        """Readiness 检查：数据库必须可访问。"""
        db.session.execute(text('SELECT 1'))
        return jsonify({'status': 'ready'})

    return app
