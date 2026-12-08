def test_health_and_readiness(client):
    health = client.get('/healthz')
    ready = client.get('/readyz')

    assert health.status_code == 200
    assert health.get_json() == {'status': 'ok'}
    assert ready.status_code == 200
    assert ready.get_json() == {'status': 'ready'}


def test_metrics_endpoint(client):
    response = client.get('/metrics')

    assert response.status_code == 200
    assert 'flask_http_request' in response.get_data(as_text=True)


def test_list_categories(client):
    response = client.get('/api/articles/categories')

    assert response.status_code == 200
    payload = response.get_json()
    assert payload['code'] == 200
    assert payload['data']['list'][0]['name'] == 'Python'


def test_register_login_and_create_article(app, client):
    app.config['_CAPTCHA'] = {
        'register': '1234',
        'login': '1234',
    }

    register = client.post(
        '/api/auth/register',
        json={
            'username': 'tester',
            'password': 'safe-password',
            'captcha_id': 'register',
            'captcha_code': '1234',
        },
    )
    assert register.status_code == 200
    assert register.get_json()['code'] == 200

    login = client.post(
        '/api/auth/login',
        json={
            'username': 'tester',
            'password': 'safe-password',
            'captcha_id': 'login',
            'captcha_code': '1234',
        },
    )
    token = login.get_json()['data']['token']

    created = client.post(
        '/api/articles',
        headers={'Authorization': f'Bearer {token}'},
        json={
            'title': 'Pipeline test',
            'content': 'Created by the automated test suite.',
            'summary': 'smoke',
            'category_id': 1,
        },
    )
    assert created.status_code == 200
    assert created.get_json()['data']['title'] == 'Pipeline test'


def test_production_configuration_fails_closed(monkeypatch):
    from api import create_app

    monkeypatch.delenv('SECRET_KEY', raising=False)
    monkeypatch.delenv('DATABASE_URL', raising=False)

    try:
        create_app('pro')
    except RuntimeError as exc:
        assert 'missing' in str(exc)
    else:
        raise AssertionError('Production must not start without secrets')
