"""
models.py
SQLAlchemy ORM models for the Booking Management module.

NOTE ON Customer / Vehicle / Branch:
Your DriveFlex Hub project already has these tables (Customer Dashboard,
Vehicle Management, Branch Management modules). The stub models below are
kept MINIMAL and use `extend_existing=True` so they won't clash with your
existing table definitions if this file is imported alongside your other
model files in the same metadata. If you already have Customer/Vehicle/Branch
models defined elsewhere, DELETE the stub classes below and instead import
your real models and point the ForeignKeys at the same table names.
"""

import enum

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DECIMAL,
    DateTime,
    Enum,
    ForeignKey,
    func,
)
from sqlalchemy.orm import relationship

from database import Base


class BookingStatus(str, enum.Enum):
    PENDING = "Pending"
    CONFIRMED = "Confirmed"
    CANCELLED = "Cancelled"


# ---------------------------------------------------------------------------
# Reference stub models (adjust / remove if these already exist in your project)
# ---------------------------------------------------------------------------

class Customer(Base):
    __tablename__ = "customers"
    __table_args__ = {"extend_existing": True}

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    email = Column(String(150), unique=True, nullable=True)
    phone = Column(String(20), nullable=True)


class Vehicle(Base):
    __tablename__ = "vehicles"
    __table_args__ = {"extend_existing": True}

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    registration_number = Column(String(50), nullable=True)


class Branch(Base):
    __tablename__ = "branches"
    __table_args__ = {"extend_existing": True}

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    location = Column(String(150), nullable=True)


# ---------------------------------------------------------------------------
# Booking model
# ---------------------------------------------------------------------------

class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)

    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False, index=True)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"), nullable=False, index=True)

    pickup_branch_id = Column(Integer, ForeignKey("branches.id"), nullable=False)
    dropoff_branch_id = Column(Integer, ForeignKey("branches.id"), nullable=False)

    pickup_datetime = Column(DateTime, nullable=False)
    return_datetime = Column(DateTime, nullable=False)

    total_amount = Column(DECIMAL(10, 2), nullable=False)

    status = Column(
        Enum(BookingStatus), default=BookingStatus.PENDING, nullable=False, index=True
    )

    cancellation_reason = Column(Text, nullable=True)
    cancelled_at = Column(DateTime, nullable=True)

    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    customer = relationship("Customer", foreign_keys=[customer_id])
    vehicle = relationship("Vehicle", foreign_keys=[vehicle_id])
    pickup_branch = relationship("Branch", foreign_keys=[pickup_branch_id])
    dropoff_branch = relationship("Branch", foreign_keys=[dropoff_branch_id])
