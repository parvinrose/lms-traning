"""
Learning Management Platform - FastAPI Backend
User Panel API with JWT Authentication
"""

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
import uvicorn

from routers import auth, courses, enrollments, progress, users
from database import engine, Base

# Create tables
# Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="LMS User Panel API",
    description="FastAPI backend for Learning Management Platform - User Panel",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8000", "http://127.0.0.1:8000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(auth.router, prefix="/api", tags=["Authentication"])
app.include_router(users.router, prefix="/api", tags=["Users"])
app.include_router(courses.router, prefix="/api", tags=["Courses"])
app.include_router(enrollments.router, prefix="/api", tags=["Enrollments"])
app.include_router(progress.router, prefix="/api", tags=["Progress"])


@app.get("/", tags=["Health"])
def root():
    return {
        "message": "LMS FastAPI Backend is running!",
        "docs": "/docs",
        "version": "1.0.0"
    }


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "healthy", "service": "LMS FastAPI"}


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)
