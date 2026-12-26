import bcrypt
from datetime import datetime, timedelta, timezone
import jwt
from config import settings


SECRET_KEY = settings.SECRET_KEY
ALGORITHM = settings.ALGORITHM


def hash_password(password: str):
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(plain:str, hashed:str):
    return bcrypt.checkpw(plain.encode(), hashed.encode())


def create_access_token(user_obj):
    now = datetime.now(timezone.utc)
    payload = {
        'sub': str(user_obj.id),
        'exp': now + timedelta(hours=settings.ACCESS_TOKEN_EXPIRE_HOURS)
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
