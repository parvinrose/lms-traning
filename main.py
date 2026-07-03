"""
main.py
FastAPI app entrypoint - Vehicle Management REST API.
Run: uvicorn main:app --reload --port 8001
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import Base, engine
from routers import vehicles

# Create tables if they don't already exist (Django migrations also manage these
# same tables — in production, let ONE side own migrations; this call is safe
# because create_all() skips tables that already exist).
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="DriveFlex Hub - Vehicle Management API",
    description="CRUD API for managing rental vehicles (Task 3)",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(vehicles.router)


@app.get("/")
def root():
    return {"message": "DriveFlex Hub Vehicle Management API is running"}


@app.get("/health")
def health_check():
    return {"status": "ok"}
