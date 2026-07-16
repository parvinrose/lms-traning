from sqlalchemy import Column, Integer, String, Numeric, JSON
from database import Base


class Vehicle(Base):
    __tablename__ = "vehicles"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    brand = Column(String(100), nullable=False)
    model = Column(String(100), nullable=False)
    fuel_type = Column(String(50), nullable=False)       # e.g. Petrol, Diesel, Electric, Hybrid
    transmission = Column(String(50), nullable=False)    # e.g. Manual, Automatic
    seating_capacity = Column(Integer, nullable=False)
    daily_rental_price = Column(Numeric(10, 2), nullable=False)
    features = Column(JSON, nullable=True)  # list of strings, e.g. ["AC", "GPS", "Bluetooth"]

    def __repr__(self):
        return f"<Vehicle {self.brand} {self.model}>"
