"""
schemas.py
----------
Pydantic v2 schemas for authentication and Customer Rental Dashboard.
"""

from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel, EmailStr, ConfigDict, field_validator


# ==========================================================
# Authentication Schemas
# ==========================================================

class CustomerCreate(BaseModel):
    full_name: str
    email: EmailStr
    password: str

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str):
        if len(value) < 6:
            raise ValueError("Password must be at least 6 characters.")
        return value


class CustomerLogin(BaseModel):
    email: EmailStr
    password: str


class CustomerOut(BaseModel):
    id: int
    full_name: str
    email: EmailStr

    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    customer_id: int | None = None


# ==========================================================
# Vehicle & Branch Schemas
# ==========================================================

class VehicleInfo(BaseModel):
    make: str
    model: str
    vehicle_type: str
    license_plate: str

    model_config = ConfigDict(from_attributes=True)


class BranchInfo(BaseModel):
    name: str
    city: str
    address: str

    model_config = ConfigDict(from_attributes=True)


# ==========================================================
# Rental Create Schema
# ==========================================================

class RentalCreate(BaseModel):
    vehicle_id: int
    branch_id: int
    start_date: date
    end_date: date
    total_cost: float
    status: Optional[str]

    @field_validator("end_date")
    @classmethod
    def validate_dates(cls, end_date, info):
        start_date = info.data.get("start_date")
        if start_date and end_date < start_date:
            raise ValueError(
                "End date must be greater than or equal to start date."
            )
        return end_date


# ==========================================================
# Rental Response Schema
# ==========================================================

class RentalDetail(BaseModel):
    rental_id: int
    vehicle: VehicleInfo
    branch: BranchInfo
    start_date: date
    end_date: date
    total_cost: float
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ==========================================================
# Dashboard Response
# ==========================================================

class RentalDashboardResponse(BaseModel):
    total_rentals: int

    booked: List[RentalDetail]
    active: List[RentalDetail]
    completed: List[RentalDetail]
    cancelled: List[RentalDetail]

    message: str | None = None


# ==========================================================
# Generic Response
# ==========================================================

class MessageResponse(BaseModel):
    message: str