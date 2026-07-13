from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import Base, engine
from settings import ALLOWED_ORIGINS
import routers
import auth_router

# Creates tables if they don't exist yet (safe no-op if already migrated)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="EmailIntern - Home Dashboard API",
    description="Aggregated dashboard endpoint combining Email, Calendar, Chat, Drive and Notifications.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)
app.include_router(routers.router)


@app.get("/health")
def health_check():
    return {"status": "ok"}
