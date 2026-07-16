from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import Base, engine
from settings import CORS_ORIGINS
from routers import vehicle_colors

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Vehicle Color Master API",
    
    description="APIs to manage available vehicle colors",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(vehicle_colors.router)


@app.get("/")
def root():
    return {"status": "Vehicle Color Master API running"}
