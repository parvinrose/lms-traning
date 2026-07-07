"""
routers/dashboard.py
---------------------
GET /api/dashboard/stats  -> Total Customers, Active Rentals Today,
                              Operational Vehicles (same logic as the
                              Django admin dashboard, same DB).
"""

from datetime import date as date_cls

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Customer, Vehicle, Rental
from ..schemas import DashboardStats, CustomerOut, VehicleOut, RentalOut

router = APIRouter(prefix="/api/dashboard", tags=["Admin Dashboard"])


@router.get("/stats", response_model=DashboardStats)
def get_dashboard_stats(db: Session = Depends(get_db)):
    """
    Returns the same three operational stats shown on the Django
    admin dashboard cards:
      - total_customers        : count of all customers
      - active_rentals_today   : rentals with status="active" whose
                                  date range includes today
      - operational_vehicles   : vehicles with status in
                                  ("available", "rented")
    """
    today = date_cls.today()

    total_customers = db.query(func.count(Customer.id)).scalar()

    active_rentals_today = (
        db.query(func.count(Rental.id))
        .filter(
            Rental.status == Rental.STATUS_ACTIVE,
            Rental.start_date <= today,
            Rental.end_date >= today,
        )
        .scalar()
    )

    operational_vehicles = (
        db.query(func.count(Vehicle.id))
        .filter(Vehicle.status.in_(Vehicle.OPERATIONAL_STATUSES))
        .scalar()
    )

    total_vehicles = db.query(func.count(Vehicle.id)).scalar()

    return DashboardStats(
        total_customers=total_customers,
        active_rentals_today=active_rentals_today,
        operational_vehicles=operational_vehicles,
        total_vehicles=total_vehicles,
        date=today,
    )


# ------------------------------------------------------------------
# Supporting read-only endpoints (handy for debugging / frontend use)
# ------------------------------------------------------------------

@router.get("/customers", response_model=list[CustomerOut])
def list_customers(db: Session = Depends(get_db)):
    return db.query(Customer).all()


@router.get("/vehicles", response_model=list[VehicleOut])
def list_vehicles(db: Session = Depends(get_db)):
    return db.query(Vehicle).all()


@router.get("/rentals", response_model=list[RentalOut])
def list_rentals(db: Session = Depends(get_db)):
    return db.query(Rental).all()
