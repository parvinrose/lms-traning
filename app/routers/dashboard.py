"""
routers/dashboard.py
---------------------
Admin Dashboard endpoints:

  GET /api/dashboard/metrics        -> 4 core Bootstrap-card metrics
  GET /api/dashboard/revenue-chart   -> monthly revenue (last N months)
  GET /api/dashboard/category-chart  -> vehicle category distribution
  GET /api/dashboard/overview         -> all of the above in one call
"""

from calendar import month_abbr
from datetime import date as date_cls, timedelta
from collections import OrderedDict

from fastapi import APIRouter, Depends, Body
from sqlalchemy import func
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Customer, Vehicle, Branch, Rental
from ..schemas import DashboardMetrics, RevenueChart, CategoryChart, DashboardOverview
from .. import settings

router = APIRouter(prefix="/api/dashboard", tags=["Admin Dashboard"])


def _compute_metrics(db: Session) -> DashboardMetrics:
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
    total_branches = db.query(func.count(Branch.id)).scalar()

    return DashboardMetrics(
        total_customers=total_customers,
        active_rentals_today=active_rentals_today,
        operational_vehicles=operational_vehicles,
        total_vehicles=total_vehicles,
        total_branches=total_branches,
        date=today,
    )


def _compute_revenue_chart(db: Session) -> RevenueChart:
    """
    Monthly revenue for the last REVENUE_CHART_MONTHS months, excluding
    cancelled rentals. Grouped in Python (not SQL) so this works
    identically on SQLite and MySQL without dialect-specific date
    functions.
    """
    months = settings.REVENUE_CHART_MONTHS
    today = date_cls.today()
    cutoff = (today.replace(day=1) - timedelta(days=30 * months))

    rentals = (
        db.query(Rental.start_date, Rental.total_cost)
        .filter(Rental.start_date >= cutoff)
        .filter(Rental.status != Rental.STATUS_CANCELLED)
        .all()
    )

    # Build an ordered dict of the last N months (oldest -> newest),
    # pre-filled with 0 so months with no rentals still show up.
    buckets = OrderedDict()
    cursor = today.replace(day=1)
    month_keys = []
    for _ in range(months + 1):
        key = (cursor.year, cursor.month)
        month_keys.append(key)
        if cursor.month == 1:
            cursor = cursor.replace(year=cursor.year - 1, month=12)
        else:
            cursor = cursor.replace(month=cursor.month - 1)
    for key in reversed(month_keys):
        buckets[key] = 0.0

    for start_date, total_cost in rentals:
        key = (start_date.year, start_date.month)
        if key in buckets:
            buckets[key] += float(total_cost or 0)

    labels = [f"{month_abbr[m]} {y}" for (y, m) in buckets.keys()]
    values = [round(v, 2) for v in buckets.values()]

    return RevenueChart(labels=labels, values=values)


def _compute_category_chart(db: Session) -> CategoryChart:
    rows = (
        db.query(Vehicle.category, func.count(Vehicle.id))
        .group_by(Vehicle.category)
        .order_by(func.count(Vehicle.id).desc())
        .all()
    )
    labels = [row[0] for row in rows]
    values = [row[1] for row in rows]
    return CategoryChart(labels=labels, values=values)


@router.get("/metrics", response_model=DashboardMetrics)
def get_metrics(db: Session = Depends(get_db)):
    """Total Registered Customers, Active Rentals Today, Operational
    Vehicles, Total Branches."""
    return _compute_metrics(db)


@router.get("/revenue-chart", response_model=RevenueChart)
def get_revenue_chart(db: Session = Depends(get_db)):
    """Monthly revenue for the last N months (excludes cancelled rentals)."""
    return _compute_revenue_chart(db)


@router.get("/category-chart", response_model=CategoryChart)
def get_category_chart(db: Session = Depends(get_db)):
    """Vehicle count grouped by category."""
    return _compute_category_chart(db)


@router.get("/overview", response_model=DashboardOverview)
def get_overview(db: Session = Depends(get_db)):
    """Everything the dashboard page needs in a single call."""
    return DashboardOverview(
        metrics=_compute_metrics(db),
        revenue_chart=_compute_revenue_chart(db),
        category_chart=_compute_category_chart(db),
    )

