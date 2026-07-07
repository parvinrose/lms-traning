"""
database.py
-----------
SQLAlchemy engine/session setup for the Branch Management API.

Connects to the SAME MySQL database used by the Django admin panel
(driveflex_hub), so branch data is shared between both frameworks.
Table name below matches Django's default auto-generated table name:
"<app_label>_<modelname_lowercase>" -> branches_branch.

For local testing without MySQL set up, this falls back to SQLite
automatically -- swap the commented line for your real MySQL
credentials when connecting to the shared DB.
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Local/testing default (SQLite file, zero config):
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "mysql+pymysql://root:123456@localhost:3306/driveflex_branch"
)

# Production / shared MySQL (same DB as Django admin panel):
# DATABASE_URL = os.getenv(
#     "DATABASE_URL",
#     "mysql+pymysql://root:your_password@localhost:3306/driveflex_hub",
# )

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """FastAPI dependency that yields a DB session per-request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
