"""
routers/rentals.py
--------------------
GET /user/rentals - secured endpoint returning the logged-in
customer's rental bookings, grouped by status (Booked / Active /
Completed / Cancelled), with vehicle and branch details attached via
SQL joins (single query, no N+1).
"""

from datetime import datetime

from sqlalchemy.orm import Session, joinedload
from fastapi import APIRouter, Depends, HTTPException, status

from ..database import get_db
from ..schemas import RentalDashboardResponse, RentalDetail, RentalCreate, VehicleInfo, BranchInfo
from ..auth import get_current_customer
from ..models import (
    Rental,
    Customer,
    Vehicle,
    Branch,
)


router = APIRouter(prefix="/user", tags=["Customer Rental Dashboard"])


@router.get("/rentals", response_model=RentalDashboardResponse)
def get_my_rentals(
    current_customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db),
):

    rentals = (
        db.query(Rental)
        .options(
            joinedload(Rental.vehicle),
            joinedload(Rental.branch)
        )
        .filter(Rental.customer_id == current_customer.id)
        .order_by(Rental.created_at.desc())
        .all()
    )

    booked = []
    active = []
    completed = []
    cancelled = []

    for r in rentals:

        detail = RentalDetail(
            rental_id=r.id,
            vehicle=VehicleInfo.model_validate(r.vehicle),
            branch=BranchInfo.model_validate(r.branch),
            start_date=r.start_date,
            end_date=r.end_date,
            total_cost=r.total_cost,
            status=r.status,
            created_at=r.created_at,
        )

        if r.status == Rental.STATUS_BOOKED:
            booked.append(detail)

        elif r.status == Rental.STATUS_ACTIVE:
            active.append(detail)

        elif r.status == Rental.STATUS_COMPLETED:
            completed.append(detail)

        elif r.status == Rental.STATUS_CANCELLED:
            cancelled.append(detail)

    return RentalDashboardResponse(
        total_rentals=len(rentals),
        booked=booked,
        active=active,
        completed=completed,
        cancelled=cancelled,
        message="Rental details fetched successfully."
    )

@router.post(
    "/rentals",
    response_model=RentalDetail,
    status_code=status.HTTP_201_CREATED,
)
def create_rental(
    rental: RentalCreate,
    current_customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db),
):

    if rental.end_date < rental.start_date:
        raise HTTPException(
            status_code=400,
            detail="End date must be after start date."
        )

    vehicle = db.query(Vehicle).filter(
        Vehicle.id == rental.vehicle_id
    ).first()

    if vehicle is None:
        raise HTTPException(
            status_code=404,
            detail="Vehicle not found."
        )

    branch = db.query(Branch).filter(
        Branch.id == rental.branch_id
    ).first()

    if branch is None:
        raise HTTPException(
            status_code=404,
            detail="Branch not found."
        )

    new_rental = Rental(
        customer_id=current_customer.id,
        vehicle_id=vehicle.id,
        branch_id=branch.id,
        start_date=rental.start_date,
        end_date=rental.end_date,
        total_cost=rental.total_cost,
        status=rental.status,
    )

    db.add(new_rental)
    db.commit()
    db.refresh(new_rental)

    return RentalDetail(
        rental_id=new_rental.id,
        vehicle=vehicle,
        branch=branch,
        start_date=new_rental.start_date,
        end_date=new_rental.end_date,
        total_cost=new_rental.total_cost,
        status=new_rental.status,
        created_at=new_rental.created_at,
    )