from sqlalchemy import Column, Integer, String, DateTime, func
from .database import Base


class Branch(Base):
    __tablename__ = "branches"  # same table Django's Branch model writes to

    id = Column(Integer, primary_key=True, index=True)
    branch_name = Column(String(150), nullable=False)
    city = Column(String(100), nullable=False)
    address = Column(String(255), nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
