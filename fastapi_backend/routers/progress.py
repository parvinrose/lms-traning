"""
Progress Router - Track and Update Learning Progress
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from models.models import Progress, Enrollment, Course, Lesson, User
from schemas.schemas import ProgressUpdate, ProgressOut
from utils.jwt_utils import get_current_user

router = APIRouter()


@router.post("/progress/update", response_model=ProgressOut)
def update_progress(
    data: ProgressUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update learning progress for an enrollment"""

    # Verify enrollment belongs to current user
    enrollment = db.query(Enrollment).filter(
        Enrollment.id == data.enrollment_id,
        Enrollment.user_id == current_user.id
    ).first()

    if not enrollment:
        raise HTTPException(status_code=404, detail="Enrollment not found")

    # Update or create progress
    progress = db.query(Progress).filter(
        Progress.enrollment_id == data.enrollment_id
    ).first()

    if not progress:
        progress = Progress(enrollment_id=data.enrollment_id)
        db.add(progress)

    progress.completed_lessons = data.completed_lessons
    progress.progress_percent = data.progress_percent

    db.commit()
    db.refresh(progress)
    return progress


@router.get("/progress/view", response_model=List[ProgressOut])
def view_all_progress(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """View all progress records for current user"""
    enrollments = db.query(Enrollment).filter(
        Enrollment.user_id == current_user.id
    ).all()

    enrollment_ids = [e.id for e in enrollments]

    progress_records = db.query(Progress).filter(
        Progress.enrollment_id.in_(enrollment_ids)
    ).all()

    return progress_records


@router.get("/progress/{enrollment_id}", response_model=ProgressOut)
def get_progress(
    enrollment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get progress for a specific enrollment"""
    enrollment = db.query(Enrollment).filter(
        Enrollment.id == enrollment_id,
        Enrollment.user_id == current_user.id
    ).first()

    if not enrollment:
        raise HTTPException(status_code=404, detail="Enrollment not found")

    progress = db.query(Progress).filter(
        Progress.enrollment_id == enrollment_id
    ).first()

    if not progress:
        raise HTTPException(status_code=404, detail="Progress record not found")

    return progress
