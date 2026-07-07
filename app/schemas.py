"""
schemas.py
----------
Pydantic v2 schemas for the Admin Dashboard API.
"""

from datetime import date
from pydantic import BaseModel, ConfigDict


class DashboardStats(BaseModel):
    """Response schema for GET /api/dashboard/stats"""

    total_customers: int
    active_rentals_today: int
    operational_vehicles: int
    total_vehicles: int
    date: date

    model_config = ConfigDict(from_attributes=True)


class CustomerOut(BaseModel):
    id: int
    full_name: str
    email: str
    phone: str
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class VehicleOut(BaseModel):
    id: int
    license_plate: str
    make: str
    model: str
    status: str
    branch: str

    model_config = ConfigDict(from_attributes=True)


class RentalOut(BaseModel):
    id: int
    customer_id: int
    vehicle_id: int
    start_date: date
    end_date: date
    status: str

    model_config = ConfigDict(from_attributes=True)
