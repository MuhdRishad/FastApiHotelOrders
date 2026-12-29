from fastapi import (
    APIRouter, status, Depends, HTTPException, Request,
    Response
)
from database import get_db
from typing import Annotated
from sqlalchemy.orm import Session
from routers.auth import (get_current_superuser)
from models import (
    Users, Employee, Gender, EmployeeStatus, Category,
    Unit, Dish
)
from pydantic import BaseModel, Field, EmailStr
from datetime import date
from .security import hash_password
from sqlalchemy.exc import IntegrityError
from .admin_functions import (
    get_employee_obj, get_employees, get_all_categories,
    get_all_units, get_all_dishes, get_dish_obj_by_id
)
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse


router = APIRouter(
    prefix='/admin',
    tags=['Admin']
)


db_dependency = Annotated[Session, Depends(get_db)]
admin_dependency = Annotated[Users, Depends(get_current_superuser)]


templates = Jinja2Templates(directory='templates')


class EmployeeCreateRequestModel(BaseModel):
    name: str = Field(min_length=3)
    username: str = Field(min_length=3)
    email: EmailStr
    password: str = Field(min_length=8)
    phone_number: str | None = Field(min_length=10, max_length=15)
    date_of_birth: date | None = None
    city: str = Field(min_length=3)
    state: str = Field(min_length=3)
    place: str = Field(min_length=3)
    address: str = Field(min_length=5)
    gender: Gender
    status: EmployeeStatus = EmployeeStatus.ACTIVE
    joined_date: date


class EmployeeUpdateRequestModel(BaseModel):
    name: str | None = Field(min_length=3)
    username: str | None = Field(min_length=3)
    email: EmailStr | None
    phone_number: str | None = Field(min_length=10, max_length=15)
    date_of_birth: date | None = None
    city: str | None = Field(min_length=3)
    state: str | None = Field(min_length=3)
    place: str | None = Field(min_length=3)
    address: str | None = Field(min_length=5)
    gender: Gender | None
    status: EmployeeStatus | None = EmployeeStatus.ACTIVE
    joined_date: date | None
    resigned_date: date | None = None
    terminated_date: date | None = None

class CategoryAndUnitCreateRequestModel(BaseModel):
    name: str


class DishCreateRquestModel(BaseModel):
    name: str = Field(min_length=2)
    code: str = Field(min_length=2)
    category_id: int = Field(gt=0)
    unit_id: int = Field(gt=0)
    amount: float = Field(gt=0)


# Page paths
@router.get('/employees_listing/', status_code=status.HTTP_200_OK)
def employees_listing_page(
    admin: admin_dependency,
    db: db_dependency,
    request: Request,
):

    employees = get_employees(db)
    return templates.TemplateResponse(
        request=request,
        name='employees_list.html',
        context={
            'employees': employees
        }
    )


@router.get('/employee/create_page/', status_code=status.HTTP_200_OK)
def create_employee_page(request: Request, admin: admin_dependency):
    return templates.TemplateResponse(
        request=request,
        name='create_employee.html'
    )


@router.get('/employee_details/{employee_id}/', status_code=status.HTTP_200_OK)
def employee_details_page(
    request: Request,
    admin: admin_dependency,
    db: db_dependency,
    employee_id: int
):

    employee_obj = get_employee_obj(db, employee_id)
    if not employee_obj:
        return RedirectResponse('/admin/employees_listing/')
    return templates.TemplateResponse(
        request=request,
        name='employee_details.html',
        context={
            'employee': employee_obj
        }
    )


@router.get('/employees/{employee_id}/edit/', status_code=status.HTTP_200_OK)
def employee_edit_page(
    db: db_dependency,
    admin: admin_dependency,
    request: Request,
    employee_id: int
):

    employee_obj = get_employee_obj(db, employee_id)
    if not employee_obj:
        return RedirectResponse('/admin/employees_listing/')
    return templates.TemplateResponse(
        request=request,
        name='edit_employee.html',
        context={
            'employee': employee_obj
        }
    )


@router.get('/categories_listing/', status_code=status.HTTP_200_OK)
def categories_listing_page(
    admin: admin_dependency,
    db: db_dependency,
    request: Request
):

    categories = get_all_categories(db)
    return templates.TemplateResponse(
        request=request,
        name='categories_list.html',
        context={
            'categories': categories
        }
    )


@router.get('/units_listing/', status_code=status.HTTP_200_OK)
def units_listing_page(
    admin: admin_dependency,
    request: Request,
    db: db_dependency
):

    units = get_all_units(db)
    return templates.TemplateResponse(
        request=request,
        name='units_list.html',
        context={
            'units': units
        }
    )


@router.get('/dishes_listing/', status_code=status.HTTP_200_OK)
def dishes_listing_page(
    admin: admin_dependency,
    db: db_dependency,
    request: Request
):

    dishes = get_all_dishes(db)
    return templates.TemplateResponse(
        request=request,
        name='dishes_list.html',
        context={
            'dishes': dishes,
        }
    )


@router.get('/dish/create_page/', status_code=status.HTTP_200_OK)
def create_dish_page(
    admin: admin_dependency,
    db: db_dependency,
    request: Request,
):

    categories = get_all_categories(db)
    units = get_all_units(db)
    return templates.TemplateResponse(
        request=request,
        name='create_dish.html',
        context={
            'categories': categories,
            'units': units
        }
    )


@router.get('/dish/{dish_id}/details/')
def dish_details_page(
    admin: admin_dependency,
    db: db_dependency,
    request: Request,
    dish_id: int
):

    dish_obj = get_dish_obj_by_id(db, dish_id)
    if not dish_obj:
        return RedirectResponse('/admin/dishes_listing/')
    return templates.TemplateResponse(
        request=request,
        name='dish_details.html',
        context={
            'dish': dish_obj
        }
    )


@router.get('/dish/{dish_id}/edit/', status_code=status.HTTP_200_OK)
def dish_edit_page(
    admin: admin_dependency,
    db: db_dependency,
    request: Request,
    dish_id: int
):

    dish_obj = get_dish_obj_by_id(db, dish_id)
    if not dish_obj:
        return RedirectResponse('/admin/dishes_listing/')
    return templates.TemplateResponse(
        request=request,
        name='edit_dish.html',
        context={
            'dish': dish_obj,
            'categories': get_all_categories(db),
            'units': get_all_units(db)
        }
    )

# Page paths end


@router.post('/employees/', status_code=status.HTTP_201_CREATED)
def create_employee(
    admin: admin_dependency,
    db: db_dependency,
    data: EmployeeCreateRequestModel
):

    user = Users(
        name=data.name,
        username=data.username,
        email=data.email,
        password=hash_password(data.password)
    )

    employee = Employee(
        user=user,
        phone_number=data.phone_number,
        date_of_birth=data.date_of_birth,
        city=data.city,
        state=data.state,
        place=data.place,
        address=data.address,
        gender=data.gender,
        status=data.status,
        joined_date=data.joined_date,
        created_by=admin.id
    )
    db.add(employee) # The user will be added too through the relationship
    try:
        db.commit()
    except IntegrityError as e:
        print('Error :', e)
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Username or Email already exists.'
        )
    db.refresh(employee)
    return employee


@router.get('/employees/', status_code=status.HTTP_200_OK)
def get_all_employees(admin: admin_dependency, db: db_dependency):
    employees = get_employees(db)
    return employees


@router.put('/employee/{employee_id}/', status_code=status.HTTP_204_NO_CONTENT)
def update_employee(
    admin: admin_dependency,
    db: db_dependency,
    employee_id: int,
    data: EmployeeUpdateRequestModel
):

    employee_obj = get_employee_obj(db, employee_id)
    if not employee_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Employee object not found'
        )

    user_obj = employee_obj.user
    if not user_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='User object not found'
        )
    user_obj.name = data.name
    user_obj.username = data.username
    user_obj.email = data.email

    employee_obj.phone_number = data.phone_number
    employee_obj.date_of_birth = data.date_of_birth
    employee_obj.city = data.city
    employee_obj.state = data.state
    employee_obj.place = data.place
    employee_obj.address = data.address
    employee_obj.gender = data.gender
    employee_obj.status = data.status
    employee_obj.joined_date = data.joined_date
    employee_obj.resigned_date = data.resigned_date
    employee_obj.terminated_date = data.terminated_date

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Username or email already exists'
        )
    return employee_obj


@router.post('/create_category/', status_code=status.HTTP_201_CREATED)
def create_category(
    admin: admin_dependency,
    db: db_dependency,
    data: CategoryAndUnitCreateRequestModel
):

    db.add(Category(name=data.name))
    db.commit()


@router.post('/create_unit/', status_code=status.HTTP_201_CREATED)
def create_unit(
    admin: admin_dependency,
    db: db_dependency,
    data: CategoryAndUnitCreateRequestModel
):

    db.add(Unit(name=data.name))
    db.commit()


@router.post('/create_dish/', status_code=status.HTTP_201_CREATED)
def create_dish(
    admin: admin_dependency,
    db: db_dependency,
    data: DishCreateRquestModel
):

    dish_obj = (
        Dish(
            name=data.name,
            code=data.code,
            category_id=data.category_id,
            unit_id=data.unit_id,
            amount=data.amount,
            created_by=admin.id
        )
    )
    db.add(dish_obj)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Name or code already used'
        )
    db.refresh(dish_obj)
    return dish_obj


@router.put('/dish/{dish_id}/')
def update_dish(
    admin: admin_dependency,
    db: db_dependency,
    data: DishCreateRquestModel,
    dish_id: int
):

    dish_obj = get_dish_obj_by_id(db, dish_id)
    if not dish_obj:
        return RedirectResponse('/admin/dishes_listing/')

    dish_obj.name = data.name
    dish_obj.code = data.code
    dish_obj.category_id = data.category_id
    dish_obj.unit_id = data.unit_id
    dish_obj.amount = data.amount

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Name or code already used'
        )
    return dish_obj
