"""
main.py
FastAPI application entrypoint for the Booking Management module.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import Base, engine
import models  # noqa: F401 - ensures models are registered on Base metadata
from bookings_router import router as bookings_router
from settings import APP_NAME, APP_VERSION, DEBUG, ALLOWED_ORIGINS

# Create tables (safe no-op if they already exist / extend_existing=True)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    debug=DEBUG,
    description=(
        "Booking Management APIs for DriveFlex Hub - booking creation, "
        "vehicle availability validation, cancellation and booking history."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(bookings_router)


@app.get("/", tags=["Health"], summary="Health check")
def root():
    return {"message": f"{APP_NAME} is running.", "version": APP_VERSION}
