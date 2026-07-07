"""
models.py
---------
SQLAlchemy model mapped to the SAME table as the Django `branches`
app (Branch). Table name matches Django's auto-generated name exactly,
so both frameworks read/write the same rows in the shared database.
"""

from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func

from .database import Base


class Branch(Base):
    __tablename__ = "branches_branch"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), unique=True, nullable=False, index=True)
    city = Column(String(100), nullable=False)
    address = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
