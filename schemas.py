"""
schemas.py
Pydantic schemas for request validation and response serialization.
"""

from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Optional, List


from pydantic import BaseModel, Field, model_validator


class BookingStatusEnum(str, Enum):
    PENDING = "Pending"
    CONFIRMED = "Confirmed"
    CANCELLED = "Cancelled"


# ---------------------------------------------------------------------------
# Create / Update
# ---------------------------------------------------------------------------

class BookingCreate(BaseModel):
    customer_id: int = Field(..., description="ID of the customer making the booking")
    vehicle_id: int = Field(..., description="ID of the vehicle to be booked")
    pickup_branch_id: int = Field(..., description="Branch where vehicle is picked up")
    dropoff_branch_id: int = Field(..., description="Branch where vehicle is dropped off")
    pickup_datetime: datetime = Field(..., description="Pickup date & time")
    return_datetime: datetime = Field(..., description="Return date & time")
    total_amount: Decimal = Field(..., gt=0, description="Total rental amount")
    status: BookingStatusEnum = Field(
        default=BookingStatusEnum.PENDING, description="Initial booking status"
    )

    @model_validator(mode="after")
    def validate_dates(self):
        now = datetime.now()

        if self.pickup_datetime < now:
            raise ValueError("Pickup date cannot be in the past.")

        if self.pickup_datetime >= self.return_datetime:
            raise ValueError("Pickup date must be before return date.")

        return self


class BookingCancel(BaseModel):
    reason: Optional[str] = Field(None, description="Optional reason for cancellation")


# ---------------------------------------------------------------------------
# Nested info blocks for responses
# ---------------------------------------------------------------------------

class CustomerInfo(BaseModel):
    id: int
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None

    class Config:
        from_attributes = True


class VehicleInfo(BaseModel):
    id: int
    name: str
    registration_number: Optional[str] = None

    class Config:
        from_attributes = True


class BranchInfo(BaseModel):
    id: int
    name: str
    location: Optional[str] = None

    class Config:
        from_attributes = True


# ---------------------------------------------------------------------------
# Output schemas
# ---------------------------------------------------------------------------

class BookingOut(BaseModel):
    id: int
    customer: CustomerInfo
    vehicle: VehicleInfo
    pickup_branch: BranchInfo
    dropoff_branch: BranchInfo
    pickup_datetime: datetime
    return_datetime: datetime
    total_amount: Decimal
    status: BookingStatusEnum
    cancellation_reason: Optional[str] = None
    cancelled_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


class BookingHistoryItem(BaseModel):
    booking_id: int
    customer_name: str
    vehicle_name: str
    pickup_datetime: datetime
    return_datetime: datetime
    status: BookingStatusEnum
    total_amount: Decimal

    class Config:
        from_attributes = True


class PaginatedBookingHistory(BaseModel):
    total: int
    page: int
    page_size: int
    total_pages: int
    results: List[BookingHistoryItem]


class AvailabilityResponse(BaseModel):
    vehicle_id: int
    available: bool
    message: str


class MessageResponse(BaseModel):
    message: str
