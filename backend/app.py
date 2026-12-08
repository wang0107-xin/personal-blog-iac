import os

from flask_migrate import Migrate
from flask.cli import with_appcontext

from api import create_app, db
from api.models import Category

app = create_app(os.environ.get('FLASK_CONFIG', 'dev'))
Migrate(app, db)


@app.cli.command('create-db')
@with_appcontext
def create_db():
    """创建所有数据库表"""
    db.create_all()
    print('数据库表创建成功！')


@app.cli.command('init-data')
@with_appcontext
def init_data():
    """初始化分类数据"""
    db.create_all()
    if Category.query.count() == 0:
        db.session.add_all([
            Category(name='Python'),
            Category(name='前端'),
            Category(name='数据库'),
            Category(name='其他'),
        ])
        db.session.commit()
        print('初始化分类数据成功！')
    else:
        print('分类数据已存在，跳过初始化')


if __name__ == '__main__':
    app.run(debug=app.config['DEBUG'], port=5000)
