"""
Enrollments Router - Enroll in courses, view enrolled courses
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from typing import List

from database import get_db
from models.models import Enrollment, Course, Progress, User
from schemas.schemas import EnrollmentCreate, EnrollmentOut
from utils.jwt_utils import get_current_user

router = APIRouter()


@router.post("/enroll", response_model=EnrollmentOut, status_code=201)
def enroll_in_course(
    data: EnrollmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Enroll current user in a course"""

    # Check course exists and is published
    course = db.query(Course).filter(
        Course.id == data.course_id,
        Course.status == "published"
    ).first()

    if not course:
        raise HTTPException(status_code=404, detail="Course not found or not published")

    # Check already enrolled
    existing = db.query(Enrollment).filter(
        Enrollment.user_id == current_user.id,
        Enrollment.course_id == data.course_id
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="Already enrolled in this course")

    # Create enrollment
    enrollment = Enrollment(
        user_id=current_user.id,
        course_id=data.course_id,
        status="active"
    )
    db.add(enrollment)
    db.flush()

    # Initialize progress tracking
    progress = Progress(
        enrollment_id=enrollment.id,
        completed_lessons=0,
        progress_percent=0.0
    )
    db.add(progress)
    db.commit()
    db.refresh(enrollment)

    return enrollment


@router.get("/my-enrollments", response_model=List[EnrollmentOut])
def my_enrollments(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List all courses current user is enrolled in"""
    enrollments = db.query(Enrollment).options(
        joinedload(Enrollment.course).joinedload(Course.instructor),
        joinedload(Enrollment.course).joinedload(Course.lessons),
        joinedload(Enrollment.progress)
    ).filter(
        Enrollment.user_id == current_user.id,
        Enrollment.status == "active"
    ).all()

    return enrollments


@router.delete("/enrollments/{enrollment_id}", status_code=204)
def drop_course(
    enrollment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Drop (unenroll) from a course"""
    enrollment = db.query(Enrollment).filter(
        Enrollment.id == enrollment_id,
        Enrollment.user_id == current_user.id
    ).first()

    if not enrollment:
        raise HTTPException(status_code=404, detail="Enrollment not found")

    enrollment.status = "dropped"
    db.commit()
