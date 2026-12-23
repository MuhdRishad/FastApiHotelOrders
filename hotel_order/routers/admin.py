from fastapi import (
    APIRouter, status, Depends
)
from database import sessionLocal
from typing import Annotated
from sqlalchemy.orm import Session
from routers.auth import (
    get_current_superuser
)
from models import Users


router = APIRouter(
    prefix='/admin',
    tags=['Admin']
)


def get_db():
    db = sessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session, Depends(get_db)]
superuser_dependancy = Annotated[Users, Depends(get_current_superuser)]


@router.post('/employees/')
def create_employee(
    user: superuser_dependancy,
    db: db_dependency
):

    return 'Success'
