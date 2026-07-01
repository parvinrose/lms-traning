from fastapi import FastAPI
from .router import router as branch_router
from .database import Base, engine

app = FastAPI(title="Rental Branch API")

@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)

app.include_router(branch_router)
