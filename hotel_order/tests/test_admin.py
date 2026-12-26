from models import Users, Employee


def test_admin_list_needed_login(client):
    response = client.get('/admin/employees/')
    assert response.status_code == 401


def test_admin_list_reject_wrong_token(client):
    response = client.get(
        '/admin/employees/',
        headers={'Authorization': 'Bearer wrong-token'}
    )
    assert response.status_code == 401


def test_database_starts_empty(test_db):
    assert test_db.query(Users).count() == 0


EMPLOYEE_PAYLOAD = {
    'name': 'Rishad',
    'username': 'rishad',
    'email': 'rishad@gmail.com',
    'password': 'Password@123',
    'phone_number': '8943634124',
    'date_of_birth': '2000-03-01',
    'city': 'Kottakkal',
    'state': 'Kerala',
    'place': 'Chunoor',
    'address': 'Kuzhikkadan (H), 676503',
    'gender': 'Male',
    'joined_date': '2026-12-12',
}

EMPLOYEE_UPDATE_PAYLOAD = {
    'name': 'Muhammed Rishad K',
    'username': 'rishad',
    'email': 'rishad@gmail.com',
    'password': 'Password@123',
    'phone_number': '8943634124',
    'date_of_birth': '2000-03-01',
    'city': 'Chattipparamba',
    'state': 'Kerala',
    'place': 'Chunoor',
    'address': 'Kuzhikkadan (H), chengottur (PO), 676503',
    'gender': 'Male',
    'joined_date': '2022-12-12',
}


def test_create_employee_success(test_db, client, auth_header):
    response = client.post(
        '/admin/employees/',
        json=EMPLOYEE_PAYLOAD,
        headers=auth_header
    )
    assert response.status_code == 201
    user = test_db.query(Users).filter(Users.username == 'rishad').first()
    assert user is not None
    assert user.employee.city == 'Kottakkal'
    assert user.password != 'Password@123'


def test_create_employee_required_login(client):
    response = client.post(
        '/admin/employees/',
        json=EMPLOYEE_PAYLOAD
    )
    assert response.status_code == 401


def test_employee_city_needed(client, auth_header):
    payload = {**EMPLOYEE_PAYLOAD, 'city': ''}
    response = client.post(
        '/admin/employees/',
        json=payload,
        headers=auth_header
    )
    assert response.status_code == 422


def test_user_duplicate_username(client, auth_header):
    client.post('/admin/employees/',json=EMPLOYEE_PAYLOAD,headers=auth_header)
    response = client.post(
        '/admin/employees/',
        json=EMPLOYEE_PAYLOAD,
        headers=auth_header
    )
    assert response.status_code == 409


def test_employee_invalid_gender(client, auth_header):
    payload = {**EMPLOYEE_PAYLOAD, 'gender': 'male'}
    response = client.post(
        '/admin/employees/',
        json=payload,
        headers=auth_header
    )
    assert response.status_code == 422


def test_employees_listing_success(client, auth_header):
    response = client.get('/admin/employees/', headers=auth_header)
    assert response.status_code == 200


def test_employees_listing_login_required(client):
    response = client.get('/admin/employees/')
    assert response.status_code == 401


def test_get_employee_not_found(client, auth_header):
    response = client.get('/admin/employee/9999999990/', headers=auth_header)
    assert response.status_code == 404


def test_employee_update_not_found(client, auth_header, employee):
    response = client.put(
        f'/admin/employee/999999999999/',
        json=EMPLOYEE_UPDATE_PAYLOAD,
        headers=auth_header
    )
    assert response.status_code == 404


def test_employee_update_login_required(client, employee):
    response = client.put(
        f'/admin/employee/{employee["id"]}/',
        json=EMPLOYEE_UPDATE_PAYLOAD
    )
    assert response.status_code == 401


def test_employee_update_success(test_db, client, auth_header, employee):
    response = client.put(
        f'/admin/employee/{employee["id"]}/',
        json=EMPLOYEE_UPDATE_PAYLOAD,
        headers=auth_header
    )
    assert response.status_code == 204
    updated = test_db.query(Employee).filter(Employee.id == 1).first()
    assert updated is not None
    assert updated.user.username == 'rishad'
    assert updated.city == 'Chattipparamba'
