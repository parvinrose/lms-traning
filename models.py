"""
models.py
SQLAlchemy ORM models. Maps to the SAME tables Django manages
(db_table = "vehicles" / "branches"), so both frameworks read/write
the same MySQL data.
"""
import enum

from sqlalchemy import (
    Column,
    Integer,
    String,
    Numeric,
    Enum,
    ForeignKey,
    DateTime,
    func,
)
from sqlalchemy.orm import relationship

from database import Base


class VehicleType(str, enum.Enum):
    hatchback = "hatchback"
    sedan = "sedan"
    suv = "suv"
    muv = "muv"
    bike = "bike"
    van = "van"
    luxury = "luxury"


class OperationalStatus(str, enum.Enum):
    available = "available"
    booked = "booked"
    under_maintenance = "under_maintenance"
    inactive = "inactive"


class Branch(Base):
    __tablename__ = "branches"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    city = Column(String(100), nullable=True)

    vehicles = relationship("Vehicle", back_populates="branch")


class Vehicle(Base):
    __tablename__ = "vehicles"

    id = Column(Integer, primary_key=True, index=True)
    branch_id = Column(Integer, ForeignKey("branches.id"), nullable=False)
    make_model = Column(String(150), nullable=False)
    vehicle_type = Column(Enum(VehicleType), nullable=False)
    license_plate = Column(String(20), unique=True, nullable=False, index=True)
    daily_rate = Column(Numeric(10, 2), nullable=False)
    operational_status = Column(
        Enum(OperationalStatus), nullable=False, default=OperationalStatus.available
    )
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    branch = relationship("Branch", back_populates="vehicles")
