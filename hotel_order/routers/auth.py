from fastapi import (
    APIRouter, status, Depends, HTTPException, Request, Response
)
from typing import Annotated
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from database import sessionLocal, get_db
from sqlalchemy.orm import Session
from models import Users
from .security import (
    verify_password, create_access_token
)
from pydantic import BaseModel
import jwt
from routers.security import SECRET_KEY, ALGORITHM
from fastapi.templating import Jinja2Templates


router = APIRouter(
    prefix='/auth',
    tags=['Auth']
)


db_dependency = Annotated[Session, Depends(get_db)]


oauth2_schema = OAuth2PasswordBearer(tokenUrl='auth/token/', auto_error=False)


templates = Jinja2Templates(directory='templates')


# Validation
class TokenResponseModel(BaseModel):
    access_token: str
    token_type: str
    is_superuser: bool


# Page paths
@router.get('/login/')
def login_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name='login.html'
    )

# Page paths end


@router.post('/token/', status_code=status.HTTP_200_OK, response_model=TokenResponseModel)
def authenticate_and_create_token(
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: db_dependency,
    response: Response
):

    user_obj = get_authenticated_admin_user(form.username, form.password, db)
    if not user_obj:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Incorrect username or password'
        )
    if not user_obj.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail='Not allowed'
        )

    access_token = create_access_token(user_obj)
    response.set_cookie(
        key='access_token',
        value=access_token,
        httponly=True,
        samesite='lax',
        secure=False,
        max_age=30 * 60,
        path='/',
    )
    return {
        'access_token': access_token,
        'token_type': 'bearer',
        'is_superuser': user_obj.is_superuser
    }


@router.post('/logout/', status_code=status.HTTP_204_NO_CONTENT)
def logout(response: Response):
    delete_cookie(response)


# Functions
def get_authenticated_admin_user(username, password, db):
    user_obj = db.query(Users).filter(Users.username==username).first()
    if not user_obj:
        return False

    verify = verify_password(password, user_obj.password)
    if not verify:
        return False
    return user_obj


def get_current_superuser(
    db: Annotated[Session, Depends(get_db)],
    header_token: Annotated[str | None, Depends(oauth2_schema)],
    request: Request
):

    credential_errors = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail='Could not validate credentials'
    )

    token = header_token or request.cookies.get('access_token')
    if not token:
        raise credential_errors
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = int(payload.get('sub'))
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


def delete_cookie(response):
    response.delete_cookie(
        key='access_token',
        path='/',
        httponly=True,
        samesite='lax',
        secure=False
    )
