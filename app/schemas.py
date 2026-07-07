"""
schemas.py
----------
Pydantic v2 schemas for the Branch Management API.
Enforces the same validation rules as the Django form:
  - Branch Name, City, Address are all required (non-blank)
  - Branch Name uniqueness is checked in the router (needs a DB query)
"""

from datetime import datetime
from pydantic import BaseModel, ConfigDict, field_validator


class BranchBase(BaseModel):
    name: str
    city: str
    address: str

    @field_validator("name")
    @classmethod
    def name_not_blank(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Branch Name is required.")
        return v

    @field_validator("city")
    @classmethod
    def city_not_blank(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("City is required.")
        return v

    @field_validator("address")
    @classmethod
    def address_not_blank(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Address is required.")
        return v


class BranchCreate(BranchBase):
    """Payload for POST /api/branches/"""
    pass


class BranchUpdate(BranchBase):
    """Payload for PUT /api/branches/{id}"""
    pass


class BranchOut(BranchBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
