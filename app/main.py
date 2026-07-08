"""
main.py
-------
FastAPI entrypoint for the Customer Rental Dashboard API.

Run with:
    uvicorn app.main:app --reload

Docs available at:
    http://127.0.0.1:8000/docs   (Swagger - has a built-in "Authorize"
                                   button once you've logged in via
                                   /auth/login)
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from .database import Base, engine
from . import settings
from .routers import auth, rentals

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    description="Secured API allowing authenticated customers to view "
                 "their rental bookings, grouped by status.",
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    first_error = exc.errors()[0]
    message = first_error.get("msg", "Invalid input.")
    return JSONResponse(status_code=422, content={"detail": message})


app.include_router(auth.router)
app.include_router(rentals.router)


@app.get("/")
def root():
    return {"message": "DriveFlex Hub Customer Rental Dashboard API is running."}


@app.get("/health")
def health_check():
    return {"status": "ok"}
