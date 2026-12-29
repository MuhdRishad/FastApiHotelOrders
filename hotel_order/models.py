from database import Base
from sqlalchemy import (
    Column, String, Integer, Boolean, DateTime,
    func, text, ForeignKey, Date, Enum, Numeric
)
import enum
from sqlalchemy.orm import relationship


class Users(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    username = Column(String, unique=True, nullable=False)
    email = Column(String, unique=True, nullable=False)
    password = Column(String, nullable=False)
    is_active = Column(
        Boolean,
        default=True,
        nullable=False,
        server_default=text("true")
    )
    is_superuser = Column(
        Boolean,
        default=False,
        nullable=False,
        server_default=text('false')
    )
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    employee = relationship(
        'Employee',
        back_populates='user',
        foreign_keys='Employee.user_id',
        uselist=False,
        cascade='all, delete-orphan',
        passive_deletes=True
    )


class EmployeeStatus(str, enum.Enum):
    ACTIVE = 'Active'
    RESIGNED = 'Resigned'
    TERMINATED = 'Terminated'


class Gender(str, enum.Enum):
    MALE = 'Male'
    FEMALE = 'Female'
    OTHER = 'Other'


def enum_values(enum_class):
    return [member.value for member in enum_class]


class Employee(Base):
    __tablename__ = 'employee'

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        Integer,
        ForeignKey('users.id', ondelete='CASCADE'),
        unique=True,
        nullable=False
    )
    phone_number = Column(String(15))
    date_of_birth = Column(Date)
    city = Column(String, nullable=False)
    state = Column(String, nullable=False)
    place = Column(String, nullable=False)
    address = Column(String, nullable=False)
    gender = Column(
        Enum(Gender, name='gender', values_callable=enum_values),
        nullable=False
    )
    status = Column(
        Enum(EmployeeStatus, name='employee_status', values_callable=enum_values),
        server_default=EmployeeStatus.ACTIVE.value,
        nullable=False
    )
    joined_date = Column(Date, nullable=False)
    resigned_date = Column(Date)
    terminated_date = Column(Date)
    created_by = Column(Integer, ForeignKey('users.id', ondelete='SET NULL'))
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    user = relationship(Users, back_populates='employee', foreign_keys=[user_id])
    creator = relationship(Users, foreign_keys=[created_by])


class Category(Base):
    __tablename__ = 'category'

    id = Column(Integer, primary_key=True)
    name = Column(String(150), nullable=False, unique=True)

    dishes = relationship(
        'Dish',
        back_populates='category',
        passive_deletes='all'
    )


class Unit(Base):
    __tablename__ = 'unit'

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False, unique=True)

    dishes = relationship(
        'Dish',
        back_populates='unit',
        passive_deletes=True
    )


class Dish(Base):
    __tablename__ = 'dish'

    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False, unique=True)
    code = Column(String(100), nullable=False, unique=True)
    category_id = Column(
        Integer,
        ForeignKey('category.id', ondelete='RESTRICT'),
        nullable=False
    )
    unit_id = Column(Integer, ForeignKey('unit.id', ondelete='SET NULL'))
    amount = Column(Numeric(10, 2), nullable=False)
    created_by = Column(Integer, ForeignKey('users.id', ondelete='SET NULL'))
    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now()
    )

    category = relationship(Category, back_populates='dishes')
    unit = relationship(Unit, back_populates='dishes')
    creator = relationship(Users, foreign_keys=[created_by])
