from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from models import VehicleColor
from sqlalchemy import func

from database import get_db
from models import VehicleColor
from schemas import VehicleColorCreate, VehicleColorUpdate, VehicleColorOut

router = APIRouter(prefix="/vehicle-colors", tags=["Vehicle Colors"])


@router.post("", response_model=VehicleColorOut, status_code=status.HTTP_201_CREATED)
def create_color(payload: VehicleColorCreate, db: Session = Depends(get_db)):
    existing = (
        db.query(VehicleColor)
        .filter(
            func.lower(VehicleColor.name) == payload.name.strip().lower(),
            VehicleColor.is_deleted.is_(False),
        )
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="Color name already exists")

    color = VehicleColor(name=payload.name.strip())
    db.add(color)
    db.commit()
    db.refresh(color)
    return color


@router.get("", response_model=list[VehicleColorOut])
def list_colors(db: Session = Depends(get_db)):
    return (
        db.query(VehicleColor)
        .filter(VehicleColor.is_deleted.is_(False))
        .order_by(VehicleColor.name)
        .all()
    )


@router.put("/{color_id}", response_model=VehicleColorOut)
def update_color(color_id: int, payload: VehicleColorUpdate, db: Session = Depends(get_db)):
    color = (
        db.query(VehicleColor)
        .filter(VehicleColor.id == color_id, VehicleColor.is_deleted.is_(False))
        .first()
    )
    if not color:
        raise HTTPException(status_code=404, detail="Color not found")

    duplicate = (
        db.query(VehicleColor)
        .filter(
            func.lower(VehicleColor.name) == payload.name.strip().lower(),
            VehicleColor.is_deleted.is_(False),
            VehicleColor.id != color_id,
        )
        .first()
    )
    if duplicate:
        raise HTTPException(status_code=400, detail="Color name already exists")

    color.name = payload.name.strip()
    db.commit()
    db.refresh(color)
    return color


@router.delete("/{color_id}", status_code=status.HTTP_200_OK)
def delete_color(color_id: int, db: Session = Depends(get_db)):
    color = (
        db.query(VehicleColor)
        .filter(VehicleColor.id == color_id, VehicleColor.is_deleted.is_(False))
        .first()
    )
    if not color:
        raise HTTPException(status_code=404, detail="Color not found")

    color.is_deleted = True
    db.commit()
    return {"message": "Color deleted successfully"}


@router.get("", response_model=list[VehicleColorOut])
def list_colors(db: Session = Depends(get_db)):
    return (
        db.query(VehicleColor)
        .filter(VehicleColor.is_deleted.is_(False))
        .order_by(VehicleColor.name)
        .all()
    )