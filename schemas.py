from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class UploadedByOut(BaseModel):
    id: int
    username: str

    model_config = ConfigDict(from_attributes=True)


class VehicleImageOut(BaseModel):
    id: int
    uuid: str
    image_url: str
    original_filename: str
    file_size: int
    content_type: str
    is_primary: bool
    uploaded_by: Optional[UploadedByOut] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class VehicleImageListResponse(BaseModel):
    success: bool = True
    count: int
    results: list[VehicleImageOut]


class VehicleImageUploadResponse(BaseModel):
    success: bool = True
    message: str = "Image(s) uploaded successfully."
    results: list[VehicleImageOut]


class SetPrimaryResponse(BaseModel):
    success: bool = True
    message: str = "Primary image updated successfully."
    data: VehicleImageOut


class DeleteResponse(BaseModel):
    success: bool = True
    message: str = "Image deleted successfully."


class ErrorResponse(BaseModel):
    success: bool = False
    message: str
