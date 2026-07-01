"""
Pydantic Schemas for Request/Response Validation
"""

from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime
from enum import Enum
from fastapi.security import OAuth2PasswordRequestForm


# ─── ENUMS ─────────────────────────────
class RoleEnum(str, Enum):
    student = "student"
    instructor = "instructor"


class CourseStatusEnum(str, Enum):
    draft = "draft"
    published = "published"
    archived = "archived"


# ─── AUTH SCHEMAS ──────────────────────
class UserRegister(BaseModel):
    name: str
    email: EmailStr
    password: str
    role: RoleEnum = RoleEnum.student


class UserLogin(BaseModel):
    email: EmailStr
    password: str


# ─── USER OUTPUT ───────────────────────
class UserOut(BaseModel):
    id: int
    name: str
    email: str
    role: RoleEnum
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# ─── TOKEN ─────────────────────────────
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class TokenData(BaseModel):
    user_id: Optional[int] = None
    role: Optional[str] = None


# ─── USER UPDATE ───────────────────────
class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None


# ─── LESSON ────────────────────────────
class LessonCreate(BaseModel):
    title: str
    content: Optional[str] = None
    video_url: Optional[str] = None
    order_index: int = 0
    duration_minutes: int = 0


class LessonOut(BaseModel):
    id: int
    course_id: int
    title: str
    content: Optional[str]
    video_url: Optional[str]
    order_index: int
    duration_minutes: int

    class Config:
        from_attributes = True


# ─── COURSE ────────────────────────────
class CourseCreate(BaseModel):
    title: str
    description: Optional[str] = None
    status: CourseStatusEnum = CourseStatusEnum.draft
    thumbnail: Optional[str] = None
    price: float = 0.0


class CourseUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[CourseStatusEnum] = None
    thumbnail: Optional[str] = None
    price: Optional[float] = None


class InstructorInfo(BaseModel):
    id: int
    name: str
    email: str

    class Config:
        from_attributes = True


class CourseOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    instructor_id: int
    status: CourseStatusEnum
    thumbnail: Optional[str]
    price: float
    created_at: datetime
    lessons: List[LessonOut] = []
    instructor: Optional[InstructorInfo] = None

    class Config:
        from_attributes = True


# ─── ENROLLMENT ───────────────────────
class EnrollmentCreate(BaseModel):
    course_id: int


class EnrollmentOut(BaseModel):
    id: int
    user_id: int
    course_id: int
    enrolled_on: datetime
    status: str
    course: Optional[CourseOut] = None

    class Config:
        from_attributes = True


# ─── PROGRESS ──────────────────────────
class ProgressUpdate(BaseModel):
    enrollment_id: int
    completed_lessons: int
    progress_percent: float


class ProgressOut(BaseModel):
    id: int
    enrollment_id: int
    completed_lessons: int
    progress_percent: float
    last_accessed: datetime

    class Config:
        from_attributes = True


# ─── RESPONSE ──────────────────────────
class MessageResponse(BaseModel):
    message: str


class PaginatedCourses(BaseModel):
    total: int
    page: int
    per_page: int
    courses: List[CourseOut]


