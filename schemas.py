"""
schemas.py
Pydantic schemas for request/response validation.
"""
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class VehicleType(str, Enum):
    hatchback = "hatchback"
    sedan = "sedan"
    suv = "suv"
    muv = "muv"
    bike = "bike"
    van = "van"
    luxury = "luxury"


class OperationalStatus(str, Enum):
    available = "available"
    booked = "booked"
    under_maintenance = "under_maintenance"
    inactive = "inactive"


class VehicleBase(BaseModel):
    branch_id: int
    make_model: str = Field(..., min_length=1, max_length=150)
    vehicle_type: VehicleType
    license_plate: str = Field(..., min_length=1, max_length=20)
    daily_rate: Decimal = Field(..., gt=0, description="Must be greater than 0")
    operational_status: OperationalStatus = OperationalStatus.available

    @field_validator("license_plate")
    @classmethod
    def normalize_plate(cls, v: str) -> str:
        return v.strip().upper()

    @field_validator("daily_rate")
    @classmethod
    def validate_rate(cls, v: Decimal) -> Decimal:
        if v <= 0:
            raise ValueError("daily_rate must be greater than 0")
        return v


class VehicleCreate(VehicleBase):
    pass


class VehicleUpdate(BaseModel):
    branch_id: Optional[int] = None
    make_model: Optional[str] = Field(None, min_length=1, max_length=150)
    vehicle_type: Optional[VehicleType] = None
    license_plate: Optional[str] = Field(None, min_length=1, max_length=20)
    daily_rate: Optional[Decimal] = Field(None, gt=0)
    operational_status: Optional[OperationalStatus] = None

    @field_validator("license_plate")
    @classmethod
    def normalize_plate(cls, v):
        return v.strip().upper() if v else v

    @field_validator("daily_rate")
    @classmethod
    def validate_rate(cls, v):
        if v is not None and v <= 0:
            raise ValueError("daily_rate must be greater than 0")
        return v


class VehicleOut(VehicleBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
