from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


class VehicleColorBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=50, examples=["Red"])


class VehicleColorCreate(VehicleColorBase):
    pass


class VehicleColorUpdate(VehicleColorBase):
    pass


class VehicleColorOut(VehicleColorBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime
