"""
crud.py
Database access / business logic layer for the Booking Management module.
"""

from datetime import datetime
from typing import Optional

from sqlalchemy import and_, or_
from sqlalchemy.orm import Session

import models
import schemas


# ---------------------------------------------------------------------------
# Existence checks
# ---------------------------------------------------------------------------

def get_customer(db: Session, customer_id: int):
    return db.query(models.Customer).filter(models.Customer.id == customer_id).first()


def get_vehicle(db: Session, vehicle_id: int):
    return db.query(models.Vehicle).filter(models.Vehicle.id == vehicle_id).first()


def get_branch(db: Session, branch_id: int):
    return db.query(models.Branch).filter(models.Branch.id == branch_id).first()


# ---------------------------------------------------------------------------
# Availability check
# ---------------------------------------------------------------------------

def is_vehicle_available(
    db: Session,
    vehicle_id: int,
    pickup_datetime: datetime,
    return_datetime: datetime,
    exclude_booking_id: Optional[int] = None,
) -> bool:
    """
    Returns True if the vehicle has NO overlapping active (Pending/Confirmed)
    booking during the requested window. Cancelled bookings never block.

    Overlap condition (classic interval overlap):
        existing.pickup < requested.return AND existing.return > requested.pickup
    """
    query = db.query(models.Booking).filter(
        models.Booking.vehicle_id == vehicle_id,
        models.Booking.status != models.BookingStatus.CANCELLED,
        models.Booking.pickup_datetime < return_datetime,
        models.Booking.return_datetime > pickup_datetime,
    )

    if exclude_booking_id:
        query = query.filter(models.Booking.id != exclude_booking_id)

    return query.first() is None


# ---------------------------------------------------------------------------
# Create booking
# ---------------------------------------------------------------------------

def create_booking(db: Session, booking: schemas.BookingCreate) -> models.Booking:
    db_booking = models.Booking(
        customer_id=booking.customer_id,
        vehicle_id=booking.vehicle_id,
        pickup_branch_id=booking.pickup_branch_id,
        dropoff_branch_id=booking.dropoff_branch_id,
        pickup_datetime=booking.pickup_datetime,
        return_datetime=booking.return_datetime,
        total_amount=booking.total_amount,
        status=booking.status.value,
    )
    db.add(db_booking)
    db.commit()
    db.refresh(db_booking)
    return db_booking


# ---------------------------------------------------------------------------
# Get single booking
# ---------------------------------------------------------------------------

def get_booking(db: Session, booking_id: int) -> Optional[models.Booking]:
    return db.query(models.Booking).filter(models.Booking.id == booking_id).first()


# ---------------------------------------------------------------------------
# Cancel booking
# ---------------------------------------------------------------------------

def cancel_booking(
    db: Session, booking: models.Booking, reason: Optional[str] = None
) -> models.Booking:
    booking.status = models.BookingStatus.CANCELLED
    booking.cancelled_at = datetime.now()
    booking.cancellation_reason = reason
    db.commit()
    db.refresh(booking)
    return booking


# ---------------------------------------------------------------------------
# List / History with filters + pagination
# ---------------------------------------------------------------------------

def list_bookings(
    db: Session,
    customer_id: Optional[int] = None,
    status: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    page: int = 1,
    page_size: int = 10,
):
    query = db.query(models.Booking)

    if customer_id is not None:
        query = query.filter(models.Booking.customer_id == customer_id)

    if status is not None:
        query = query.filter(models.Booking.status == status)

    if start_date is not None:
        query = query.filter(models.Booking.pickup_datetime >= start_date)

    if end_date is not None:
        query = query.filter(models.Booking.return_datetime <= end_date)

    total = query.count()

    results = (
        query.order_by(models.Booking.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    return results, total
