from pydantic import BaseModel, field_validator
from datetime import datetime
from typing import Optional


class BranchBase(BaseModel):
    branch_name: str
    city: str
    address: str

    @field_validator("branch_name")
    @classmethod
    def branch_name_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError("Branch name cannot be empty.")
        return v.strip()

    @field_validator("city")
    @classmethod
    def city_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError("City cannot be empty.")
        return v.strip()


class BranchCreate(BranchBase):
    pass


class BranchUpdate(BranchBase):
    pass


class BranchOut(BranchBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
