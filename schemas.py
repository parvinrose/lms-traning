from typing import List, Optional, Annotated

from pydantic import BaseModel, Field


class VehicleBase(BaseModel):
    brand: str
    model: str
    fuel_type: str
    transmission: str
    seating_capacity: int
    daily_rental_price: float
    features: List[str] = Field(default_factory=list)


class VehicleCreate(VehicleBase):
    pass


class VehicleOut(VehicleBase):
    id: int

    model_config = {
        "from_attributes": True
    }


class VehicleCompareRequest(BaseModel):
    vehicle_ids: Annotated[
        List[int],
        Field(
            min_length=1,
            max_length=3,
            description="List of vehicle IDs to compare (minimum 1 and maximum 3 vehicles)"
        )
    ]


class VehicleCompareResponse(BaseModel):
    total_compared: int
    vehicles: List[VehicleOut]