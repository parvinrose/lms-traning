"""
main.py
-------
FastAPI entrypoint for the DriveFlex Hub Admin Dashboard API.

Run with:
    uvicorn app.main:app --reload

Docs available at:
    http://127.0.0.1:8000/docs
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import Base, engine
from . import settings
from .routers import dashboard

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    description="API exposing key rental metrics and Chart.js-ready "
                 "chart data for the Admin Dashboard.",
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

app.include_router(dashboard.router)


@app.get("/")
def root():
    return {"message": "DriveFlex Hub Admin Dashboard API is running."}


@app.get("/health")
def health_check():
    return {"status": "ok"}
