"""
Run this once to populate sample vehicle data for testing.
Usage: python seed_data.py
"""
from database import SessionLocal, engine, Base
import models

Base.metadata.create_all(bind=engine)

sample_vehicles = [
    {
        "brand": "Maruti Suzuki",
        "model": "Swift",
        "fuel_type": "Petrol",
        "transmission": "Manual",
        "seating_capacity": 5,
        "daily_rental_price": 1200.00,
        "features": ["AC", "Power Steering", "Bluetooth", "Airbags"],
    },
    {
        "brand": "Hyundai",
        "model": "Creta",
        "fuel_type": "Diesel",
        "transmission": "Automatic",
        "seating_capacity": 5,
        "daily_rental_price": 2500.00,
        "features": ["AC", "Sunroof", "Touchscreen Infotainment", "Rear Camera", "Cruise Control"],
    },
    {
        "brand": "Tata",
        "model": "Nexon EV",
        "fuel_type": "Electric",
        "transmission": "Automatic",
        "seating_capacity": 5,
        "daily_rental_price": 3000.00,
        "features": ["AC", "Fast Charging", "Touchscreen Infotainment", "360 Camera"],
    },
    {
        "brand": "Toyota",
        "model": "Innova Crysta",
        "fuel_type": "Diesel",
        "transmission": "Manual",
        "seating_capacity": 7,
        "daily_rental_price": 3500.00,
        "features": ["AC", "Captain Seats", "Rear Entertainment", "Airbags"],
    },
    {
        "brand": "Honda",
        "model": "City",
        "fuel_type": "Petrol",
        "transmission": "Automatic",
        "seating_capacity": 5,
        "daily_rental_price": 2200.00,
        "features": ["AC", "Sunroof", "Bluetooth", "Cruise Control"],
    },
]

db = SessionLocal()
try:
    existing_count = db.query(models.Vehicle).count()
    if existing_count > 0:
        print(f"Vehicles table already has {existing_count} rows. Skipping seed.")
    else:
        for v in sample_vehicles:
            db.add(models.Vehicle(**v))
        db.commit()
        print(f"Seeded {len(sample_vehicles)} vehicles successfully.")
finally:
    db.close()
