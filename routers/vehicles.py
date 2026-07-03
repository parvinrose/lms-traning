"""
routers/vehicles.py
CRUD endpoints for Vehicle Management.
"""

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

import models
import schemas
from database import get_db

router = APIRouter(prefix="/vehicles", tags=["Vehicles"])


def _get_vehicle_or_404(db: Session, vehicle_id: int) -> models.Vehicle:
    vehicle = db.query(models.Vehicle).filter(models.Vehicle.id == vehicle_id).first()
    if not vehicle:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vehicle not found",
        )
    return vehicle


def _assert_unique_plate(db: Session, plate: str, exclude_id: Optional[int] = None):
    q = db.query(models.Vehicle).filter(
        models.Vehicle.license_plate == plate.upper().strip()
    )

    if exclude_id:
        q = q.filter(models.Vehicle.id != exclude_id)

    if q.first():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A vehicle with this license plate already exists",
        )


# ---------- CREATE ----------
@router.post("/", response_model=schemas.VehicleOut, status_code=status.HTTP_201_CREATED)
def create_vehicle(payload: schemas.VehicleCreate, db: Session = Depends(get_db)):
    payload.license_plate = payload.license_plate.upper().strip()

    _assert_unique_plate(db, payload.license_plate)

    vehicle = models.Vehicle(**payload.model_dump())

    db.add(vehicle)

    try:
        db.commit()
        db.refresh(vehicle)
    except IntegrityError as e:
        db.rollback()
        print(e)
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e.orig),
            )

    return vehicle


# ---------- READ ----------
@router.get("/", response_model=List[schemas.VehicleOut])
def list_vehicles(
    branch_id: Optional[int] = None,
    vehicle_type: Optional[schemas.VehicleType] = None,
    operational_status: Optional[schemas.OperationalStatus] = None,
    search: Optional[str] = Query(None),
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    query = db.query(models.Vehicle)

    if branch_id is not None:
        query = query.filter(models.Vehicle.branch_id == branch_id)

    if vehicle_type is not None:
        query = query.filter(models.Vehicle.vehicle_type == vehicle_type)

    if operational_status is not None:
        query = query.filter(models.Vehicle.operational_status == operational_status)

    if search:
        search = f"%{search}%"
        query = query.filter(
            (models.Vehicle.make_model.ilike(search))
            | (models.Vehicle.license_plate.ilike(search))
        )

    return query.order_by(models.Vehicle.id.desc()).offset(skip).limit(limit).all()


# ---------- READ ONE ----------
@router.get("/{vehicle_id}", response_model=schemas.VehicleOut)
def get_vehicle(vehicle_id: int, db: Session = Depends(get_db)):
    return _get_vehicle_or_404(db, vehicle_id)


# ---------- UPDATE ----------
@router.put("/{vehicle_id}", response_model=schemas.VehicleOut)
def update_vehicle(
    vehicle_id: int,
    payload: schemas.VehicleUpdate,
    db: Session = Depends(get_db),
):
    vehicle = _get_vehicle_or_404(db, vehicle_id)

    data = payload.model_dump(exclude_unset=True)

    if "license_plate" in data:
        data["license_plate"] = data["license_plate"].upper().strip()
        _assert_unique_plate(
            db,
            data["license_plate"],
            exclude_id=vehicle_id,
        )

    for key, value in data.items():
        setattr(vehicle, key, value)

    try:
        db.commit()
        db.refresh(vehicle)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="License plate must be unique",
        )

    return vehicle


# ---------- DELETE ----------
@router.delete("/{vehicle_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_vehicle(vehicle_id: int, db: Session = Depends(get_db)):
    vehicle = _get_vehicle_or_404(db, vehicle_id)

    db.delete(vehicle)
    db.commit()

    return None