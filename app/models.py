"""
models.py
---------
SQLAlchemy models for Customers (auth), Vehicles, Branches, and
Rentals. Table names are kept simple/self-contained for this module;
adjust to match your existing DriveFlex Hub tables if wiring this
into the shared MySQL database (see README).
"""

from sqlalchemy import Column, Integer, String, Float, Date, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from .database import Base


class Customer(Base):
    """Authenticated customer / user account."""
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(150), nullable=False)
    email = Column(String(254), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    rentals = relationship("Rental", back_populates="customer")


class Branch(Base):
    __tablename__ = "branches"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), unique=True, nullable=False)
    city = Column(String(100), nullable=False)
    address = Column(String(255), nullable=False)

    rentals = relationship("Rental", back_populates="branch")


class Vehicle(Base):
    __tablename__ = "vehicles"

    id = Column(Integer, primary_key=True, index=True)
    make = Column(String(50), nullable=False)
    model = Column(String(50), nullable=False)
    vehicle_type = Column(String(50), nullable=False)   # e.g. Sedan, SUV, Hatchback
    license_plate = Column(String(20), unique=True, nullable=False)

    rentals = relationship("Rental", back_populates="vehicle")


class Rental(Base):
    __tablename__ = "rentals"

    STATUS_BOOKED = "Booked"
    STATUS_ACTIVE = "Active"
    STATUS_COMPLETED = "Completed"
    STATUS_CANCELLED = "Cancelled"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False, index=True)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"), nullable=False)
    branch_id = Column(Integer, ForeignKey("branches.id"), nullable=False)

    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    total_cost = Column(Float, nullable=False)
    status = Column(String(20), nullable=False, default=STATUS_BOOKED)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    customer = relationship("Customer", back_populates="rentals")
    vehicle = relationship("Vehicle", back_populates="rentals")
    branch = relationship("Branch", back_populates="rentals")
