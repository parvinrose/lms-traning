"""
seed_data.py
------------
Populate sample Customers, Branches, Vehicles, and Rentals covering
all four statuses (Booked, Active, Completed, Cancelled), plus a
second customer with their own separate rentals -- useful for
verifying that /user/rentals only ever returns the logged-in
customer's own data.

Run with:
    python seed_data.py

Sample login credentials created:
    email: arun@example.com     password: password123
    email: priya@example.com    password: password123
"""

from datetime import date, timedelta, datetime, timezone

from app.database import SessionLocal, Base, engine
from app.models import Customer, Branch, Vehicle, Rental
from app.auth import hash_password

Base.metadata.create_all(bind=engine)

db = SessionLocal()
today = date.today()

# --- Customers ---
def get_or_create_customer(full_name, email, password):
    customer = db.query(Customer).filter(Customer.email == email).first()
    if not customer:
        customer = Customer(full_name=full_name, email=email, hashed_password=hash_password(password))
        db.add(customer)
        db.commit()
        db.refresh(customer)
    return customer

arun = get_or_create_customer("Arun Kumar", "arun@example.com", "password123")
priya = get_or_create_customer("Priya Sharma", "priya@example.com", "password123")

# --- Branches ---
def get_or_create_branch(name, city, address):
    branch = db.query(Branch).filter(Branch.name == name).first()
    if not branch:
        branch = Branch(name=name, city=city, address=address)
        db.add(branch)
        db.commit()
        db.refresh(branch)
    return branch

cbe_branch = get_or_create_branch("Coimbatore Main Branch", "Coimbatore", "123 RS Puram, Coimbatore")
chn_branch = get_or_create_branch("Chennai Central Branch", "Chennai", "45 Anna Salai, Chennai")

# --- Vehicles ---
def get_or_create_vehicle(make, model, vehicle_type, plate):
    vehicle = db.query(Vehicle).filter(Vehicle.license_plate == plate).first()
    if not vehicle:
        vehicle = Vehicle(make=make, model=model, vehicle_type=vehicle_type, license_plate=plate)
        db.add(vehicle)
        db.commit()
        db.refresh(vehicle)
    return vehicle

swift = get_or_create_vehicle("Maruti", "Swift", "Hatchback", "TN37AB1234")
innova = get_or_create_vehicle("Toyota", "Innova", "SUV", "TN37AB1235")
city_car = get_or_create_vehicle("Honda", "City", "Sedan", "TN37AB1236")
nexon = get_or_create_vehicle("Tata", "Nexon", "SUV", "TN37AB1237")

# --- Rentals for Arun: one of each status ---
rental_plan = [
    (arun, swift, cbe_branch, 3, 6, 4500.0, Rental.STATUS_BOOKED, -1),        # upcoming
    (arun, innova, chn_branch, -1, 2, 9000.0, Rental.STATUS_ACTIVE, -2),      # active now
    (arun, city_car, cbe_branch, -15, -10, 6000.0, Rental.STATUS_COMPLETED, -16),  # past
    (arun, nexon, cbe_branch, -8, -5, 5200.0, Rental.STATUS_CANCELLED, -9),   # cancelled
    # Priya has her own separate rental - used to verify data isolation
    (priya, swift, chn_branch, 1, 4, 4800.0, Rental.STATUS_BOOKED, -1),
]

created_count = 0
for customer, vehicle, branch, start_offset, end_offset, cost, status, created_offset in rental_plan:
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
        created_at = datetime.now(timezone.utc) + timedelta(days=created_offset)
        db.add(Rental(
            customer_id=customer.id,
            vehicle_id=vehicle.id,
            branch_id=branch.id,
            start_date=start_date,
            end_date=end_date,
            total_cost=cost,
            status=status,
            created_at=created_at,
        ))
        created_count += 1

db.commit()
db.close()

print(f"Seeded 2 customers, 2 branches, 4 vehicles, and {created_count} new rentals.")
print("Login with: arun@example.com / password123  (has 4 rentals, one per status)")
print("Login with: priya@example.com / password123 (has 1 rental - for isolation testing)")
