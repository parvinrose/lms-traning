"""
main.py
-------
FastAPI entrypoint for the DriveFlex Hub Branch Management API.

Run with:
    uvicorn app.main:app --reload

Docs available at:
    http://127.0.0.1:8000/docs   (Swagger)
    http://127.0.0.1:8000/redoc
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from .database import Base, engine
from .routers import branches

# Create tables if they don't already exist (safe no-op if Django
# migrations already created them on the shared MySQL DB).
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="DriveFlex Hub - Branch Management API",
    description="REST API for full CRUD management of rental company branches.",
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


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Return the first, friendliest validation message instead of
    FastAPI's default verbose error list - easier for the frontend
    to display inline."""
    first_error = exc.errors()[0]
    message = first_error.get("msg", "Invalid input.")
    return JSONResponse(status_code=422, content={"detail": message})


app.include_router(branches.router)


@app.get("/")
def root():
    return {"message": "DriveFlex Hub Branch Management API is running."}


@app.get("/health")
def health_check():
    return {"status": "ok"}
