from fastapi.testclient import TestClient
from main import app
from sqlalchemy import create_engine
from config import settings
from sqlalchemy.orm import sessionmaker
from database import Base, get_db
import pytest
from models import Users, Employee
from routers.security import hash_password


TEST_DATABASE_URL = settings.TEST_DATABASE_URL


assert TEST_DATABASE_URL and TEST_DATABASE_URL.endswith('_test_db'), 'Refusing to run for non test datatabase'


engine = create_engine(TEST_DATABASE_URL)


testingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture
def setup_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def test_db(setup_database):
    db = testingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def client(test_db):
    def override_get_db():
        yield test_db

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def superuser(test_db):
    user = Users(
        name='Admin',
        username='admin',
        email='admin@gmail.com',
        password=hash_password('admin'),
        is_superuser=True
    )
    test_db.add(user)
    test_db.commit()
    test_db.refresh(user)
    return user


@pytest.fixture
def auth_header(client, superuser):
    response = client.post(
        '/auth/token/',
        data={'username': 'admin', 'password': 'admin'}
    )
    assert response.status_code == 200, response.text
    token = response.json()['access_token']
    client.cookies.clear()
    return {'Authorization': f'Bearer {token}'}


@pytest.fixture
def employee(client, test_db, auth_header):
    payload = {
        'name': 'Employee 1',
        'username': 'emp1',
        'email': 'emp1@gmail.com',
        'password': 'Password@123',
        'phone_number': '8848004848',
        'date_of_birth': '2000-03-01',
        'city': 'Kottakkal',
        'state': 'Kerala',
        'place': 'Chunoor',
        'address': 'Kuzhikkadan (H), 676503',
        'gender': 'Male',
        'joined_date': '2026-12-12',
    }
    response = client.post(
        '/admin/employees/',
        json=payload,
        headers=auth_header
    )
    assert response.status_code == 201
    return response.json()
