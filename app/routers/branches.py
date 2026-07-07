"""
routers/branches.py
--------------------
Full CRUD API for Branch Management.

  GET    /api/branches/          -> list all branches
  GET    /api/branches/{id}      -> get a single branch
  POST   /api/branches/          -> create a branch (validates + duplicate check)
  PUT    /api/branches/{id}      -> update a branch (validates + duplicate check)
  DELETE /api/branches/{id}      -> delete a branch
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Branch
from ..schemas import BranchCreate, BranchUpdate, BranchOut

router = APIRouter(prefix="/api/branches", tags=["Branch Management"])


def _check_duplicate_name(db: Session, name: str, exclude_id: int | None = None):
    """Case-insensitive duplicate-name check, mirroring the Django form."""
    query = db.query(Branch).filter(func.lower(Branch.name) == name.lower())
    if exclude_id is not None:
        query = query.filter(Branch.id != exclude_id)
    if query.first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A branch with this name already exists.",
        )


@router.get("/", response_model=list[BranchOut])
def list_branches(db: Session = Depends(get_db)):
    """Branch Listing - always queries fresh, so the list reflects
    the latest data after every create/update/delete."""
    return db.query(Branch).order_by(Branch.name).all()


@router.get("/{branch_id}", response_model=BranchOut)
def get_branch(branch_id: int, db: Session = Depends(get_db)):
    branch = db.query(Branch).filter(Branch.id == branch_id).first()
    if not branch:
        raise HTTPException(status_code=404, detail="Branch not found.")
    return branch


@router.post("/", response_model=BranchOut, status_code=status.HTTP_201_CREATED)
def create_branch(payload: BranchCreate, db: Session = Depends(get_db)):
    """Create Branch - validates required fields (via schema) and
    prevents duplicate branch names before saving."""
    _check_duplicate_name(db, payload.name)

    branch = Branch(name=payload.name, city=payload.city, address=payload.address)
    db.add(branch)
    db.commit()
    db.refresh(branch)
    return branch


@router.put("/{branch_id}", response_model=BranchOut)
def update_branch(branch_id: int, payload: BranchUpdate, db: Session = Depends(get_db)):
    """Edit Branch - same validation rules apply on update; the
    uniqueness check excludes the branch's own current record."""
    branch = db.query(Branch).filter(Branch.id == branch_id).first()
    if not branch:
        raise HTTPException(status_code=404, detail="Branch not found.")

    _check_duplicate_name(db, payload.name, exclude_id=branch_id)

    branch.name = payload.name
    branch.city = payload.city
    branch.address = payload.address
    db.commit()
    db.refresh(branch)
    return branch


@router.delete("/{branch_id}", status_code=status.HTTP_200_OK)
def delete_branch(branch_id: int, db: Session = Depends(get_db)):
    """Delete Branch - the frontend is responsible for showing a
    confirmation dialog before calling this endpoint."""
    branch = db.query(Branch).filter(Branch.id == branch_id).first()
    if not branch:
        raise HTTPException(status_code=404, detail="Branch not found.")

    name = branch.name
    db.delete(branch)
    db.commit()
    return {"message": f'Branch "{name}" was deleted successfully.'}
