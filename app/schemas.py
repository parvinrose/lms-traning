from datetime import date
from typing import List
from pydantic import BaseModel, ConfigDict


class DashboardMetrics(BaseModel):
    total_customers: int
    active_rentals_today: int
    operational_vehicles: int
    total_vehicles: int
    total_branches: int
    date: date

    model_config = ConfigDict(from_attributes=True)


class MonthlyRevenuePoint(BaseModel):
    month: str
    revenue: float

    model_config = ConfigDict(from_attributes=True)


class RevenueChart(BaseModel):
    labels: List[str]
    values: List[float]

    model_config = ConfigDict(from_attributes=True)


class VehicleCategoryPoint(BaseModel):
    category: str
    count: int

    model_config = ConfigDict(from_attributes=True)


class CategoryChart(BaseModel):
    labels: List[str]
    values: List[int]

    model_config = ConfigDict(from_attributes=True)


class DashboardOverview(BaseModel):
    metrics: DashboardMetrics
    revenue_chart: RevenueChart
    category_chart: CategoryChart

    model_config = ConfigDict(from_attributes=True)