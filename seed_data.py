"""
seed_data.py
------------
Populate a few sample branches so the API/frontend has data to show
immediately.

Run with:
    python seed_data.py
"""

from app.database import SessionLocal, Base, engine
from app.models import Branch

Base.metadata.create_all(bind=engine)

db = SessionLocal()

sample_branches = [
    ("Coimbatore Main Branch", "Coimbatore", "123 RS Puram, Coimbatore, Tamil Nadu"),
    ("Chennai Central Branch", "Chennai", "45 Anna Salai, Chennai, Tamil Nadu"),
    ("Bangalore Koramangala Branch", "Bangalore", "78 Koramangala 4th Block, Bangalore"),
]

created_count = 0
for name, city, address in sample_branches:
    existing = db.query(Branch).filter(Branch.name == name).first()
    if not existing:
        db.add(Branch(name=name, city=city, address=address))
        created_count += 1

db.commit()
db.close()

print(f"Seeded {created_count} new branch(es).")
