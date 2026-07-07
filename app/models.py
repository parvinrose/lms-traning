"""
models.py
---------
SQLAlchemy models mapped to the SAME tables as the Django
`dashboard` app (Customer, Vehicle, Rental). Table names match
Django's auto-generated names exactly, so both frameworks read/write
the same rows in the shared MySQL database.
"""

from sqlalchemy import Column, Integer, String, Boolean, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from .database import Base


class Customer(Base):
    __tablename__ = "dashboard_customer"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(150), nullable=False)
    email = Column(String(254), unique=True, nullable=False)
    phone = Column(String(20), default="")
    joined_on = Column(DateTime(timezone=True), server_default=func.now())
    is_active = Column(Boolean, default=True)

    rentals = relationship("Rental", back_populates="customer")


class Vehicle(Base):
    __tablename__ = "dashboard_vehicle"

    STATUS_AVAILABLE = "available"
    STATUS_RENTED = "rented"
    STATUS_MAINTENANCE = "maintenance"
    STATUS_OUT_OF_SERVICE = "out_of_service"
    OPERATIONAL_STATUSES = [STATUS_AVAILABLE, STATUS_RENTED]

    id = Column(Integer, primary_key=True, index=True)
    license_plate = Column(String(20), unique=True, nullable=False)
    make = Column(String(50), nullable=False)
    model = Column(String(50), nullable=False)
    status = Column(String(20), default=STATUS_AVAILABLE)
    branch = Column(String(100), default="")

    rentals = relationship("Rental", back_populates="vehicle")


class Rental(Base):
    __tablename__ = "dashboard_rental"

    STATUS_ACTIVE = "active"
    STATUS_COMPLETED = "completed"
    STATUS_CANCELLED = "cancelled"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("dashboard_customer.id"), nullable=False)
    vehicle_id = Column(Integer, ForeignKey("dashboard_vehicle.id"), nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    status = Column(String(20), default=STATUS_ACTIVE)

    customer = relationship("Customer", back_populates="rentals")
    vehicle = relationship("Vehicle", back_populates="rentals")
