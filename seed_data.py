"""
seed_data.py
------------
Populate sample Customers, Vehicles, and Rentals so /api/dashboard/stats
returns real numbers immediately. Mirrors the Django management command
`seed_dashboard_data` so both sides show identical stats when pointed at
the same shared database.

Run with:
    python seed_data.py
"""

from datetime import date, timedelta

from app.database import SessionLocal, Base, engine
from app.models import Customer, Vehicle, Rental

Base.metadata.create_all(bind=engine)

db = SessionLocal()

today = date.today()

names = [
    "Arun Kumar", "Priya Sharma", "Karthik Raj", "Divya Menon",
    "Suresh Babu", "Meena Iyer", "Vignesh S", "Lakshmi Narayanan",
    "Rahul Verma", "Sneha Reddy",
]

customers = []
for i, name in enumerate(names):
    email = f"{name.split()[0].lower()}{i}@example.com"
    existing = db.query(Customer).filter(Customer.email == email).first()
    if not existing:
        existing = Customer(full_name=name, email=email, phone=f"98765{i:05d}")
        db.add(existing)
        db.commit()
        db.refresh(existing)
    customers.append(existing)

vehicle_data = [
    ("TN37AB1234", "Maruti", "Swift", Vehicle.STATUS_AVAILABLE),
    ("TN37AB1235", "Hyundai", "i20", Vehicle.STATUS_RENTED),
    ("TN37AB1236", "Toyota", "Innova", Vehicle.STATUS_RENTED),
    ("TN37AB1237", "Honda", "City", Vehicle.STATUS_AVAILABLE),
    ("TN37AB1238", "Tata", "Nexon", Vehicle.STATUS_MAINTENANCE),
    ("TN37AB1239", "Mahindra", "XUV300", Vehicle.STATUS_AVAILABLE),
    ("TN37AB1240", "Kia", "Seltos", Vehicle.STATUS_OUT_OF_SERVICE),
    ("TN37AB1241", "Maruti", "Baleno", Vehicle.STATUS_RENTED),
]

vehicles = []
for plate, make, model, status in vehicle_data:
    existing = db.query(Vehicle).filter(Vehicle.license_plate == plate).first()
    if not existing:
        existing = Vehicle(license_plate=plate, make=make, model=model, status=status, branch="Coimbatore")
        db.add(existing)
        db.commit()
        db.refresh(existing)
    vehicles.append(existing)

rented_vehicles = [v for v in vehicles if v.status == Vehicle.STATUS_RENTED]

rental_plan = [
    (rented_vehicles[0], -1, 2, Rental.STATUS_ACTIVE),
    (rented_vehicles[1], 0, 3, Rental.STATUS_ACTIVE),
    (rented_vehicles[2] if len(rented_vehicles) > 2 else vehicles[0], -10, -5, Rental.STATUS_COMPLETED),
    (vehicles[3], 2, 5, Rental.STATUS_ACTIVE),
    (vehicles[4], -3, -1, Rental.STATUS_CANCELLED),
]

created_count = 0
for idx, (vehicle, start_offset, end_offset, status) in enumerate(rental_plan):
    customer = customers[idx % len(customers)]
    start_date = today + timedelta(days=start_offset)
    end_date = today + timedelta(days=end_offset)
    existing = (
        db.query(Rental)
        .filter(
            Rental.customer_id == customer.id,
            Rental.vehicle_id == vehicle.id,
            Rental.start_date == start_date,
            Rental.end_date == end_date,
        )
        .first()
    )
    if not existing:
        db.add(Rental(
            customer_id=customer.id,
            vehicle_id=vehicle.id,
            start_date=start_date,
            end_date=end_date,
            status=status,
        ))
        db.commit()
        created_count += 1

print(f"Seeded {len(customers)} customers, {len(vehicles)} vehicles, and {created_count} new rentals.")

db.close()
