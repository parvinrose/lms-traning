from sqlalchemy import Column, Integer, String, Boolean, DateTime, func

from database import Base


class VehicleColor(Base):
    __tablename__ = "vehicle_colors"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False, unique=True, index=True)
    is_deleted = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
