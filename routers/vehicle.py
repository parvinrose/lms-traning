from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

import models
import schemas
from database import get_db
from settings import MIN_COMPARE_VEHICLES 

router = APIRouter(prefix="/vehicles", tags=["Vehicles"])


@router.get("/", response_model=List[schemas.VehicleOut])
def list_vehicles(db: Session = Depends(get_db)):
    """Return all vehicles (used by frontend to populate the picker)."""
    return db.query(models.Vehicle).all()


@router.get("/{vehicle_id}", response_model=schemas.VehicleOut)
def get_vehicle(vehicle_id: int, db: Session = Depends(get_db)):
    vehicle = db.query(models.Vehicle).filter(models.Vehicle.id == vehicle_id).first()
    if not vehicle:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Vehicle with id {vehicle_id} not found",
        )
    return vehicle


@router.post("/", response_model=schemas.VehicleOut, status_code=status.HTTP_201_CREATED)
def create_vehicle(vehicle: schemas.VehicleCreate, db: Session = Depends(get_db)):
    db_vehicle = models.Vehicle(**vehicle.model_dump())
    db.add(db_vehicle)
    db.commit()
    db.refresh(db_vehicle)
    return db_vehicle


@router.post("/compare", response_model=schemas.VehicleCompareResponse)
def compare_vehicles(
    payload: schemas.VehicleCompareRequest, db: Session = Depends(get_db)
):
    """
    Compare up to MAX_COMPARE_VEHICLES vehicles by ID.
    - Rejects requests with more than the allowed max (handled by schema conlist too).
    - Rejects if any vehicle ID is invalid / not found.
    """
    vehicle_ids = payload.vehicle_ids

    # Extra safety net in case validation is bypassed
    if len(vehicle_ids) > MAX_COMPARE_VEHICLES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"You can compare a maximum of {MAX_COMPARE_VEHICLES} vehicles at a time",
        )

    # Remove duplicate IDs while preserving order
    unique_ids = list(dict.fromkeys(vehicle_ids))

    vehicles = (
        db.query(models.Vehicle).filter(models.Vehicle.id.in_(unique_ids)).all()
    )

    found_ids = {v.id for v in vehicles}
    missing_ids = [vid for vid in unique_ids if vid not in found_ids]

    if missing_ids:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Invalid vehicle ID(s): {missing_ids}",
        )

    # Preserve the order the user requested
    vehicles_sorted = sorted(vehicles, key=lambda v: unique_ids.index(v.id))

    return schemas.VehicleCompareResponse(
        total_compared=len(vehicles_sorted), vehicles=vehicles_sorted
    )


@router.get("/compare/by-ids", response_model=schemas.VehicleCompareResponse)
def compare_vehicles_via_query(
    ids: str = Query(..., description="Comma separated vehicle IDs, e.g. 1,2,3"),
    db: Session = Depends(get_db),
):
    """Convenience GET version: /vehicles/compare/by-ids?ids=1,2,3"""
    try:
        parsed_ids = [int(i.strip()) for i in ids.split(",") if i.strip()]
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="IDs must be a comma separated list of integers",
        )

    if not parsed_ids:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="No vehicle IDs provided"
        )

    payload = schemas.VehicleCompareRequest(vehicle_ids=parsed_ids)
    return compare_vehicles(payload, db)
