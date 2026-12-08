import pytest

from api import create_app, db
from api.models import Category


@pytest.fixture()
def app(tmp_path, monkeypatch):
    monkeypatch.setenv(
        'DATABASE_URL',
        f"sqlite:///{tmp_path / 'test.db'}",
    )
    monkeypatch.setenv('SECRET_KEY', 'test-secret')
    monkeypatch.setenv('REDIS_ENABLED', 'false')

    application = create_app('test')
    application.config.update(TESTING=True)

    with application.app_context():
        db.create_all()
        db.session.add(Category(name='Python'))
        db.session.commit()

    yield application

    with application.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()
