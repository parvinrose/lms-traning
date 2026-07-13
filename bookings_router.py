"""
bookings_router.py
All Booking Management API endpoints.
Flat-file router (no sub-package), consistent with project convention.
"""

import math
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

import crud
import models
import schemas
from database import get_db
from settings import DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE

router = APIRouter(tags=["Bookings"])


# ---------------------------------------------------------------------------
# 1. Create Booking
# ---------------------------------------------------------------------------

@router.post(
    "/bookings",
    response_model=schemas.BookingOut,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new booking",
)
def create_booking(booking: schemas.BookingCreate, db: Session = Depends(get_db)):
    # Validate customer exists
    if not crud.get_customer(db, booking.customer_id):
        raise HTTPException(status_code=404, detail="Customer not found.")

    # Validate vehicle exists
    if not crud.get_vehicle(db, booking.vehicle_id):
        raise HTTPException(status_code=404, detail="Vehicle not found.")

    # Validate branches exist
    if not crud.get_branch(db, booking.pickup_branch_id):
        raise HTTPException(status_code=404, detail="Pickup branch not found.")

    if not crud.get_branch(db, booking.dropoff_branch_id):
        raise HTTPException(status_code=404, detail="Drop-off branch not found.")

    # Check vehicle availability for the requested window
    available = crud.is_vehicle_available(
        db,
        vehicle_id=booking.vehicle_id,
        pickup_datetime=booking.pickup_datetime,
        return_datetime=booking.return_datetime,
    )

    if not available:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Vehicle is not available for the selected dates.",
        )

    new_booking = crud.create_booking(db, booking)
    return new_booking


# ---------------------------------------------------------------------------
# 2. Vehicle Availability Check
# ---------------------------------------------------------------------------

@router.get(
    "/vehicles/{vehicle_id}/availability",
    response_model=schemas.AvailabilityResponse,
    summary="Check vehicle availability for a date range",
)
def check_availability(
    vehicle_id: int,
    pickup_datetime: datetime = Query(..., description="Requested pickup date & time"),
    return_datetime: datetime = Query(..., description="Requested return date & time"),
    db: Session = Depends(get_db),
):
    if not crud.get_vehicle(db, vehicle_id):
        raise HTTPException(status_code=404, detail="Vehicle not found.")

    if pickup_datetime >= return_datetime:
        raise HTTPException(
            status_code=422, detail="Pickup date must be before return date."
        )

    available = crud.is_vehicle_available(
        db, vehicle_id, pickup_datetime, return_datetime
    )

    message = (
        "Vehicle is available for the selected dates."
        if available
        else "Vehicle is not available for the selected dates."
    )

    return schemas.AvailabilityResponse(
        vehicle_id=vehicle_id, available=available, message=message
    )


# ---------------------------------------------------------------------------
# 3. Booking History (Customer-specific)
# IMPORTANT: This must be declared BEFORE /bookings/{booking_id}, otherwise
# FastAPI would match the literal path "/bookings/history" against the
# {booking_id} int path param and fail with a 422 parsing error.
# ---------------------------------------------------------------------------

@router.get(
    "/bookings/history",
    response_model=schemas.PaginatedBookingHistory,
    summary="Get booking history for a specific customer",
)
def get_booking_history(
    customer_id: int = Query(..., description="Customer ID to fetch history for"),
    status_filter: Optional[schemas.BookingStatusEnum] = Query(
        None, alias="status", description="Filter by booking status"
    ),
    start_date: Optional[datetime] = Query(None, description="Filter: pickup date from"),
    end_date: Optional[datetime] = Query(None, description="Filter: return date until"),
    page: int = Query(1, ge=1),
    page_size: int = Query(DEFAULT_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE),
    db: Session = Depends(get_db),
):
    if not crud.get_customer(db, customer_id):
        raise HTTPException(status_code=404, detail="Customer not found.")

    results, total = crud.list_bookings(
        db,
        customer_id=customer_id,
        status=status_filter.value if status_filter else None,
        start_date=start_date,
        end_date=end_date,
        page=page,
        page_size=page_size,
    )

    history_items = [
        schemas.BookingHistoryItem(
            booking_id=b.id,
            customer_name=b.customer.name if b.customer else "N/A",
            vehicle_name=b.vehicle.name if b.vehicle else "N/A",
            pickup_datetime=b.pickup_datetime,
            return_datetime=b.return_datetime,
            status=b.status,
            total_amount=b.total_amount,
        )
        for b in results
    ]

    return schemas.PaginatedBookingHistory(
        total=total,
        page=page,
        page_size=page_size,
        total_pages=math.ceil(total / page_size) if page_size else 0,
        results=history_items,
    )


# ---------------------------------------------------------------------------
# 4. Get Booking Details (single) - declared AFTER /bookings/history
# ---------------------------------------------------------------------------

@router.get(
    "/bookings/{booking_id}",
    response_model=schemas.BookingOut,
    summary="Get booking details by ID",
)
def get_booking_details(booking_id: int, db: Session = Depends(get_db)):
    booking = crud.get_booking(db, booking_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found.")
    return booking


# ---------------------------------------------------------------------------
# 5. Booking Cancellation
# ---------------------------------------------------------------------------

@router.put(
    "/bookings/{booking_id}/cancel",
    response_model=schemas.BookingOut,
    summary="Cancel a booking",
)
def cancel_booking(
    booking_id: int,
    payload: schemas.BookingCancel = schemas.BookingCancel(),
    db: Session = Depends(get_db),
):
    booking = crud.get_booking(db, booking_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found.")

    if booking.status == models.BookingStatus.CANCELLED:
        raise HTTPException(status_code=400, detail="Booking is already cancelled.")

    return crud.cancel_booking(db, booking, reason=payload.reason)


# ---------------------------------------------------------------------------
# 6. Get All Bookings (Admin view, with filters + pagination)
# ---------------------------------------------------------------------------

@router.get(
    "/bookings",
    response_model=schemas.PaginatedBookingHistory,
    summary="Get all bookings (Admin view)",
)
def get_all_bookings(
    status_filter: Optional[schemas.BookingStatusEnum] = Query(
        None, alias="status", description="Filter by booking status"
    ),
    start_date: Optional[datetime] = Query(None, description="Filter: pickup date from"),
    end_date: Optional[datetime] = Query(None, description="Filter: return date until"),
    page: int = Query(1, ge=1),
    page_size: int = Query(DEFAULT_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE),
    db: Session = Depends(get_db),
):
    results, total = crud.list_bookings(
        db,
        status=status_filter.value if status_filter else None,
        start_date=start_date,
        end_date=end_date,
        page=page,
        page_size=page_size,
    )

    history_items = [
        schemas.BookingHistoryItem(
            booking_id=b.id,
            customer_name=b.customer.name if b.customer else "N/A",
            vehicle_name=b.vehicle.name if b.vehicle else "N/A",
            pickup_datetime=b.pickup_datetime,
            return_datetime=b.return_datetime,
            status=b.status,
            total_amount=b.total_amount,
        )
        for b in results
    ]

    return schemas.PaginatedBookingHistory(
        total=total,
        page=page,
        page_size=page_size,
        total_pages=math.ceil(total / page_size) if page_size else 0,
        results=history_items,
    )


