from database import Base
from sqlalchemy import (
    Column, String, Integer, Boolean, DateTime,
    func, text
)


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
