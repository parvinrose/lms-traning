import enum
from sqlalchemy import (
    Column,
    BigInteger,
    String,
    Boolean,
    DateTime,
)
from database import Base


class RoleEnum(str, enum.Enum):
    CUSTOMER = "customer"
    ADMIN_STAFF = "admin_staff"


class User(Base):
    __tablename__ = "accounts_user"

    id = Column(BigInteger, primary_key=True, index=True)

    name = Column(String(150), nullable=False)

    email = Column(String(254), unique=True, index=True, nullable=False)

    password = Column(String(128), nullable=False)

    role = Column(String(20), nullable=False, default=RoleEnum.CUSTOMER.value)

    created_at = Column(
        DateTime,
        nullable=False,
    )

    is_active = Column(Boolean, default=True, nullable=False)

    is_staff = Column(Boolean, default=False, nullable=False)

    is_superuser = Column(Boolean, default=False, nullable=False)