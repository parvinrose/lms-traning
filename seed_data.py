"""
seed_data.py
------------
Populate sample Branches, Customers, Vehicles, and Rentals spread
across the last 6 months, so the dashboard metrics and both charts
have real data to show immediately. Mirrors the Django seeder so
numbers match if this API is pointed at the same shared database.

Run with:
    python seed_data.py
"""

import random
from datetime import timedelta, date

from app.database import SessionLocal, Base, engine
from app.models import Branch, Customer, Vehicle, Rental

Base.metadata.create_all(bind=engine)

db = SessionLocal()
today = date.today()

# --- Branches ---
branch_data = [
    ("Coimbatore Main Branch", "Coimbatore", "123 RS Puram, Coimbatore"),
    ("Chennai Central Branch", "Chennai", "45 Anna Salai, Chennai"),
    ("Bangalore Koramangala Branch", "Bangalore", "78 Koramangala 4th Block"),
]
branches = []
for name, city, address in branch_data:
    b = db.query(Branch).filter(Branch.name == name).first()
    if not b:
        b = Branch(name=name, city=city, address=address)
        db.add(b)
        db.commit()
        db.refresh(b)
    branches.append(b)

# --- Customers ---
names = [
    "Arun Kumar", "Priya Sharma", "Karthik Raj", "Divya Menon",
    "Suresh Babu", "Meena Iyer", "Vignesh S", "Lakshmi Narayanan",
    "Rahul Verma", "Sneha Reddy",
]
customers = []
for i, name in enumerate(names):
    email = f"{name.split()[0].lower()}{i}@example.com"
    c = db.query(Customer).filter(Customer.email == email).first()
    if not c:
        c = Customer(full_name=name, email=email, phone=f"98765{i:05d}")
        db.add(c)
        db.commit()
        db.refresh(c)
    customers.append(c)

# --- Vehicles (spread across categories) ---
vehicle_data = [
    ("TN37AB1234", "Maruti", "Swift", "Hatchback", Vehicle.STATUS_AVAILABLE),
    ("TN37AB1235", "Hyundai", "i20", "Hatchback", Vehicle.STATUS_RENTED),
    ("TN37AB1236", "Toyota", "Innova", "SUV", Vehicle.STATUS_RENTED),
    ("TN37AB1237", "Honda", "City", "Sedan", Vehicle.STATUS_AVAILABLE),
    ("TN37AB1238", "Tata", "Nexon", "SUV", Vehicle.STATUS_MAINTENANCE),
    ("TN37AB1239", "Mahindra", "XUV300", "SUV", Vehicle.STATUS_AVAILABLE),
    ("TN37AB1240", "Kia", "Seltos", "SUV", Vehicle.STATUS_OUT_OF_SERVICE),
    ("TN37AB1241", "Maruti", "Baleno", "Hatchback", Vehicle.STATUS_RENTED),
    ("TN37AB1242", "Mercedes", "C-Class", "Luxury", Vehicle.STATUS_AVAILABLE),
    ("TN37AB1243", "Toyota", "Innova Crysta", "Van", Vehicle.STATUS_AVAILABLE),
]
vehicles = []
for plate, make, model, category, status in vehicle_data:
    v = db.query(Vehicle).filter(Vehicle.license_plate == plate).first()
    if not v:
        v = Vehicle(
            license_plate=plate, make=make, model=model, category=category,
            status=status, branch_id=random.choice(branches).id,
        )
        db.add(v)
        db.commit()
        db.refresh(v)
    vehicles.append(v)

# --- Rentals spread across the last 6 months ---
rental_statuses = [Rental.STATUS_COMPLETED, Rental.STATUS_COMPLETED, Rental.STATUS_ACTIVE, Rental.STATUS_CANCELLED]
created_count = 0

for month_offset in range(6, -1, -1):
    for _ in range(random.randint(3, 6)):
        start_date = today - timedelta(days=month_offset * 30 + random.randint(0, 25))
        end_date = start_date + timedelta(days=random.randint(2, 7))
        customer = random.choice(customers)
        vehicle = random.choice(vehicles)
        branch_id = vehicle.branch_id or random.choice(branches).id
        cost = round(random.uniform(2000, 12000), 2)
        status = random.choice(rental_statuses)

        exists = db.query(Rental).filter(
            Rental.customer_id == customer.id,
            Rental.vehicle_id == vehicle.id,
            Rental.start_date == start_date,
            Rental.end_date == end_date,
        ).first()
        if not exists:
            db.add(Rental(
                customer_id=customer.id, vehicle_id=vehicle.id, branch_id=branch_id,
                start_date=start_date, end_date=end_date,
                total_cost=cost, status=status,
            ))
            created_count += 1

# --- Ensure at least 2 rentals are Active *today* ---
for vehicle in vehicles[:2]:
    customer = random.choice(customers)
    branch_id = vehicle.branch_id or branches[0].id
    start_date = today - timedelta(days=1)
    end_date = today + timedelta(days=2)
    exists = db.query(Rental).filter(
        Rental.customer_id == customer.id,
        Rental.vehicle_id == vehicle.id,
        Rental.start_date == start_date,
        Rental.end_date == end_date,
    ).first()
    if not exists:
        db.add(Rental(
            customer_id=customer.id, vehicle_id=vehicle.id, branch_id=branch_id,
            start_date=start_date, end_date=end_date,
            total_cost=round(random.uniform(3000, 8000), 2),
            status=Rental.STATUS_ACTIVE,
        ))
        created_count += 1

db.commit()
db.close()

print(f"Seeded {len(branches)} branches, {len(customers)} customers, "
      f"{len(vehicles)} vehicles, and {created_count} new rentals.")
