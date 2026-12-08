# 多环境配置：dev 本地开发 / pro 临时云环境 / test 自动化测试
import logging
import os


def _as_bool(value, default=False):
    if value is None:
        return default
    return value.strip().lower() in {'1', 'true', 'yes', 'on'}


class Config:
    """基础配置。敏感值不能在生产环境中使用默认值。"""

    DEBUG = False
    TESTING = False
    LEVEL_LOG = logging.INFO
    SECRET_KEY = None
    SQLALCHEMY_DATABASE_URI = None
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    REDIS_ENABLED = True
    REDIS_HOST = os.environ.get('REDIS_HOST', '127.0.0.1')
    REDIS_PORT = int(os.environ.get('REDIS_PORT', '6379'))
    REDIS_PASSWORD = os.environ.get('REDIS_PASSWORD', '')

    CORS_ORIGINS = [
        origin.strip()
        for origin in os.environ.get(
            'CORS_ORIGINS',
            'http://localhost:5173,http://127.0.0.1:5173',
        ).split(',')
        if origin.strip()
    ]

    IMAGE_CODE_REDIS_EXPIRES = 300
    JWT_TOKEN_REDIS_EXPIRES = 60 * 60 * 24


class DevConfig(Config):
    """仅用于本地开发。生产环境不能继承这些默认值。"""

    DEBUG = True
    SECRET_KEY = os.environ.get(
        'SECRET_KEY',
        'dev-only-secret-not-for-production',
    )
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        'sqlite:///blog.db',
    )
    REDIS_ENABLED = _as_bool(os.environ.get('REDIS_ENABLED'), True)


class ProConfig(Config):
    """临时云环境。缺少必需变量时由 create_app 立即失败。"""

    SECRET_KEY = os.environ.get('SECRET_KEY')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL')
    REDIS_ENABLED = _as_bool(os.environ.get('REDIS_ENABLED'), True)


class TestConfig(Config):
    TESTING = True
    SECRET_KEY = 'test-only-secret'
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        'sqlite:///:memory:',
    )
    REDIS_ENABLED = False


config_dict = {
    'dev': DevConfig,
    'pro': ProConfig,
    'test': TestConfig,
}
