import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
)

from sqlalchemy.orm import relationship

from database import Base


# ==========================
# User Model
# ==========================

class User(Base):
    __tablename__ = "users"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    username = Column(
        String(150),
        unique=True,
        nullable=False
    )

    password = Column(
        String(255),
        nullable=False
    )


    # User uploaded images
    images = relationship(
        "VehicleImage",
        back_populates="uploaded_by"
    )


# ==========================
# Vehicle Image Model
# ==========================

class VehicleImage(Base):
    __tablename__ = "vehicle_images"


    id = Column(
        Integer,
        primary_key=True,
        index=True
    )


    uuid = Column(
        String(36),
        unique=True,
        default=lambda: str(uuid.uuid4()),
        index=True
    )


    image_path = Column(
        String(500),
        nullable=False
    )


    image_url = Column(
        String(500),
        nullable=False
    )


    original_filename = Column(
        String(255),
        nullable=False
    )


    file_size = Column(
        Integer,
        nullable=False
    )


    content_type = Column(
        String(100),
        nullable=False
    )


    is_primary = Column(
        Boolean,
        default=False,
        nullable=False
    )


    uploaded_by_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=True
    )


    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )


    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )


    # Relationship with User
    uploaded_by = relationship(
        "User",
        back_populates="images"
    )