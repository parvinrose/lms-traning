"""
Courses Router - Browse, Create, Manage Courses
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional

from database import get_db
from models.models import Course, Lesson, Enrollment, User
from schemas.schemas import CourseCreate, CourseUpdate, CourseOut, LessonCreate, LessonOut, PaginatedCourses
from utils.jwt_utils import get_current_user, require_instructor

router = APIRouter()


# ─── Public / Student Endpoints ─────────────────────────────

@router.get("/courses", response_model=PaginatedCourses)
def list_courses(
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=50),
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """List all published courses with pagination"""
    query = db.query(Course).filter(Course.status == "published").options(
        joinedload(Course.instructor),
        joinedload(Course.lessons)
    )

    if search:
        query = query.filter(
            Course.title.ilike(f"%{search}%") |
            Course.description.ilike(f"%{search}%")
        )

    total = query.count()
    courses = query.offset((page - 1) * per_page).limit(per_page).all()

    return {
        "total": total,
        "page": page,
        "per_page": per_page,
        "courses": courses
    }


@router.get("/courses/{course_id}", response_model=CourseOut)
def get_course(course_id: int, db: Session = Depends(get_db)):
    """Get course details with lessons"""

    course = db.query(Course).options(
        joinedload(Course.instructor),
        joinedload(Course.lessons)
    ).filter(Course.id == course_id).first()

    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    return course

# ─── Instructor Endpoints ────────────────────────────────────

@router.post("/courses", response_model=CourseOut, status_code=201)
def create_course(
    course_data: CourseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_instructor)
):
    """Create a new course (instructor only)"""
    course = Course(
        title=course_data.title,
        description=course_data.description,
        instructor_id=current_user.id,
        status=course_data.status,
        thumbnail=course_data.thumbnail,
        price=course_data.price
    )
    db.add(course)
    db.commit()
    db.refresh(course)
    return course


@router.put("/courses/{course_id}", response_model=CourseOut)
def update_course(
    course_id: int,
    course_data: CourseUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_instructor)
):
    """Update course (instructor who owns it)"""
    course = db.query(Course).filter(
        Course.id == course_id,
        Course.instructor_id == current_user.id
    ).first()

    if not course:
        raise HTTPException(status_code=404, detail="Course not found or unauthorized")

    for field, value in course_data.dict(exclude_unset=True).items():
        setattr(course, field, value)

    db.commit()
    db.refresh(course)
    return course


@router.delete("/courses/{course_id}", status_code=204)
def delete_course(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_instructor)
):
    """Delete course (instructor who owns it)"""
    course = db.query(Course).filter(
        Course.id == course_id,
        Course.instructor_id == current_user.id
    ).first()

    if not course:
        raise HTTPException(status_code=404, detail="Course not found or unauthorized")

    db.delete(course)
    db.commit()


@router.get("/my-courses", response_model=List[CourseOut])
def my_courses(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_instructor)
):
    """Get all courses by current instructor"""
    return db.query(Course).options(
        joinedload(Course.lessons)
    ).filter(Course.instructor_id == current_user.id).all()


# ─── Lesson Endpoints ────────────────────────────────────────

@router.post("/courses/{course_id}/lessons", response_model=LessonOut, status_code=201)
def add_lesson(
    course_id: int,
    lesson_data: LessonCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_instructor)
):
    """Add lesson to course (instructor only)"""
    course = db.query(Course).filter(
        Course.id == course_id,
        Course.instructor_id == current_user.id
    ).first()

    if not course:
        raise HTTPException(status_code=404, detail="Course not found or unauthorized")

    lesson = Lesson(
        course_id=course_id,
        title=lesson_data.title,
        content=lesson_data.content,
        video_url=lesson_data.video_url,
        order_index=lesson_data.order_index,
        duration_minutes=lesson_data.duration_minutes
    )
    db.add(lesson)
    db.commit()
    db.refresh(lesson)
    return lesson


@router.delete("/lessons/{lesson_id}", status_code=204)
def delete_lesson(
    lesson_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_instructor)
):
    """Delete a lesson (instructor who owns the course)"""
    lesson = db.query(Lesson).join(Course).filter(
        Lesson.id == lesson_id,
        Course.instructor_id == current_user.id
    ).first()

    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found or unauthorized")

    db.delete(lesson)
    db.commit()
