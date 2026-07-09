"""
models.py
---------
SQLAlchemy models mapped to the SAME tables as the Django `dashboard`
app (Branch, Customer, Vehicle, Rental). Table names match Django's
auto-generated names exactly, so both frameworks read/write the same
rows in the shared database.
"""

from sqlalchemy import Column, Integer, String, Text, Numeric, Date, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from .database import Base


class Branch(Base):
    __tablename__ = "dashboard_branch"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), unique=True, nullable=False)
    city = Column(String(100), nullable=False)
    address = Column(Text, nullable=False)

    vehicles = relationship("Vehicle", back_populates="branch")
    rentals = relationship("Rental", back_populates="branch")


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
    category = Column(String(20), default="Hatchback")
    status = Column(String(20), default=STATUS_AVAILABLE)
    branch_id = Column(Integer, ForeignKey("dashboard_branch.id"), nullable=True)

    branch = relationship("Branch", back_populates="vehicles")
    rentals = relationship("Rental", back_populates="vehicle")


class Rental(Base):
    __tablename__ = "dashboard_rental"

    STATUS_BOOKED = "Booked"
    STATUS_ACTIVE = "Active"
    STATUS_COMPLETED = "Completed"
    STATUS_CANCELLED = "Cancelled"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("dashboard_customer.id"), nullable=False)
    vehicle_id = Column(Integer, ForeignKey("dashboard_vehicle.id"), nullable=False)
    branch_id = Column(Integer, ForeignKey("dashboard_branch.id"), nullable=True)

    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    total_cost = Column(Numeric(10, 2), default=0)
    status = Column(String(20), default=STATUS_BOOKED)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    customer = relationship("Customer", back_populates="rentals")
    vehicle = relationship("Vehicle", back_populates="rentals")
    branch = relationship("Branch", back_populates="rentals")


class DashboardMetric(Base):
    __tablename__ = "dashboard_metrics"

    id = Column(Integer, primary_key=True, index=True)
    total_customers = Column(Integer)
    active_rentals_today = Column(Integer)
    operational_vehicles = Column(Integer)
    total_vehicles = Column(Integer)
    total_branches = Column(Integer)
    date = Column(Date)


class RevenueChartData(Base):
    __tablename__ = "dashboard_revenue_chart"

    id = Column(Integer, primary_key=True, index=True)
    month = Column(String(20))
    revenue = Column(Numeric(10, 2))


class CategoryChartData(Base):
    __tablename__ = "dashboard_category_chart"

    id = Column(Integer, primary_key=True, index=True)
    category = Column(String(50))
    count = Column(Integer)


class DashboardOverviewData(Base):
    __tablename__ = "dashboard_overview"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(100))
    created_at = Column(DateTime(timezone=True), server_default=func.now())