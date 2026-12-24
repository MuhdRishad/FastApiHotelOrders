import bcrypt
from datetime import datetime, timedelta, timezone
import jwt


SECRET_KEY = 'bfce57b849f34d1b3f17635901eb64e77095950b7a58289a5a61c9f837ffbd91'
ALGORITHM = 'HS256'


def hash_password(password: str):
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(plain:str, hashed:str):
    return bcrypt.checkpw(plain.encode(), hashed.encode())


def create_access_token(user_obj):
    now = datetime.now(timezone.utc)
    payload = {
        'sub': str(user_obj.id),
        'exp': now + timedelta(hours=1)
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
