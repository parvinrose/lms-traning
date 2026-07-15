from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from database import Base, engine
from routers import login
from routers import vehicle_images
from settings import CORS_ORIGINS, MEDIA_ROOT

app = FastAPI(
    title="EmailIntern - Vehicle Image Management API",
    description="Upload, view, delete and set primary images for vehicles.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve uploaded images statically, e.g. /media/vehicle_images/1/xyz.jpg
app.mount("/media", StaticFiles(directory=MEDIA_ROOT), name="media")

app.include_router(login.router)
app.include_router(vehicle_images.router)



@app.on_event("startup")
def on_startup():
    # Create tables if they don't exist yet. Skip this and use
    # Alembic/migrations instead if you prefer managed schema changes.
    Base.metadata.create_all(bind=engine)


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok"}
