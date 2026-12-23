from fastapi import (
    APIRouter, status, Depends, HTTPException
)
from typing import Annotated
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from database import sessionLocal
from sqlalchemy.orm import Session
from models import Users
from .security import (
    verify_password, create_access_token
)
from pydantic import BaseModel
import jwt
from routers.security import SECRET_KEY, ALGORITHM


router = APIRouter(
    prefix='/auth',
    tags=['Auth']
)


def get_db():
    db = sessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session, Depends(get_db)]


oauth2_schema = OAuth2PasswordBearer(tokenUrl='auth/token/')


# Validation
class TokenResponseModel(BaseModel):
    access_token: str
    token_type: str


@router.post('/token/', status_code=status.HTTP_200_OK, response_model=TokenResponseModel)
def authenticate_and_create_token(
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: db_dependency
):

    user_obj = get_authenticated_admin_user(form.username, form.password, db)
    if not user_obj:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Incorrect username or password'
        )
    if not user_obj.is_superuser or not user_obj.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail='Not allowed'
        )

    access_token = create_access_token(user_obj)
    return {
        'access_token': access_token,
        'token_type': 'bearer'
    }


# Functions
def get_authenticated_admin_user(username, password, db):
    user_obj = db.query(Users).filter(Users.username==username).first()
    verify = verify_password(password, user_obj.password)
    if not user_obj or not verify:
        return False

    return user_obj


def get_current_superuser(
    db: Annotated[Session, Depends(get_db)],
    token: Annotated[str, Depends(oauth2_schema)]
):

    credential_errors = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail='Could not validate credentials'
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get('sub')
    except (jwt.InvalidTokenError, KeyError, ValueError) as e:
        print('Error: ', e)
        raise credential_errors
    
    user_obj = db.get(Users, user_id)
    if not user_obj or not user_obj.is_active:
        raise credential_errors
    if not user_obj.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail='Not allowed'
        )
    return user_obj
