from fastapi_app.database import Base, engine
import fastapi_app.models

Base.metadata.create_all(bind=engine)
print("Tables created")