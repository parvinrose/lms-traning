"""
main.py
-------
FastAPI entrypoint for the DriveFlex Hub Admin Dashboard API.

Run with:
    uvicorn app.main:app --reload

Docs available at:
    http://127.0.0.1:8000/docs   (Swagger)
    http://127.0.0.1:8000/redoc
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import Base, engine
from .routers import dashboard

# Create tables if they don't already exist (safe no-op if Django
# migrations already created them on the shared MySQL DB).
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="DriveFlex Hub - Admin Dashboard API",
    description="REST API exposing operational statistics: total customers, "
                 "active rentals today, and operational vehicles.",
    version="1.0.0",
)

# CORS - adjust allow_origins for your Vue.js frontend URL(s)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(dashboard.router)


@app.get("/")
def root():
    return {"message": "DriveFlex Hub Admin Dashboard API is running."}


@app.get("/health")
def health_check():
    return {"status": "ok"}
