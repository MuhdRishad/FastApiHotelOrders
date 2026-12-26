from routers.security import hash_password, verify_password, create_access_token
import jwt
from datetime import datetime, timedelta, timezone
import pytest
from models import Users
from routers.auth import SECRET_KEY, ALGORITHM


@pytest.fixture
def user():
    return Users(id=1, name='Test', username='test', email='test@gmail.com')


def test_hash_is_not_plain_password():
    hashed = hash_password('test@123')
    assert hashed != 'test@123'


def test_verify_correct_password():
    hashed = hash_password('test@123')
    assert verify_password('test@123', hashed) is True


def test_verify_wrong_password():
    hashed = hash_password('test@123')
    assert verify_password('wrong_password', hashed) is False


def test_verify_access_token(user):
    token = create_access_token(user)
    decoded = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    assert decoded['sub'] == str(user.id)
