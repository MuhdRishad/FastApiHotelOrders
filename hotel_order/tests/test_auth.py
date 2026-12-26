

def test_login_without_data(client):
    response = client.post(
        '/auth/token/',
        data={}
    )
    assert response.status_code == 422


def test_admin_login_success(client, superuser):
    response = client.post(
        '/auth/token/',
        data={'username': 'admin', 'password': 'admin'}
    )
    assert response.status_code == 200
    json_data = response.json()
    assert json_data['access_token']
    assert json_data['token_type'] == 'bearer'


def test_admin_login_wrong_password(client, superuser):
    response = client.post(
        '/auth/token/',
        data={'username': 'admin', 'password': 'wrong-password'}
    )
    assert response.status_code == 401


def test_admin_login_wrong_username(client, superuser):
    response = client.post(
        '/auth/token/',
        data={'username': 'wrong-username', 'password': 'admin'}
    )
    assert response.status_code == 401


def test_inactive_superuser_forbidden(test_db, client, superuser):
    superuser.is_active = False
    test_db.commit()

    response = client.post(
        '/auth/token/',
        data={'username': 'admin', 'password': 'admin'}
    )
    assert response.status_code == 403
