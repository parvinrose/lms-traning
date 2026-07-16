from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import models
from database import engine
from routers import vehicle
from settings import APP_NAME, DEBUG, FRONTEND_ORIGIN

# Create tables if they don't exist
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=APP_NAME,
    description="API for comparing up to 3 vehicles by Brand, Model, Fuel Type, "
    "Transmission, Seating Capacity, Daily Rental Price and Features.",
    version="1.0.0",
    debug=DEBUG,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_ORIGIN, "http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(vehicle.router)


@app.get("/")
def root():
    return {"message": f"{APP_NAME} is running", "docs": "/docs"}


@app.get("/health")
def health_check():
    return {"status": "ok"}
