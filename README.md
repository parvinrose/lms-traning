# DriveFlex Hub — Admin Dashboard API (FastAPI)

FastAPI backend exposing the same operational statistics shown on the
Django Admin Dashboard, reading from the **same shared MySQL database**.

## 1. Folder Structure

```
driveflex_dashboard_api/
├── requirements.txt
├── seed_data.py              # sample data (mirrors Django seeder)
└── app/
    ├── main.py                # FastAPI app entrypoint
    ├── database.py            # SQLAlchemy engine/session
    ├── models.py               # ORM models (same tables as Django)
    ├── schemas.py              # Pydantic response schemas
    └── routers/
        └── dashboard.py        # GET /api/dashboard/stats + supporting endpoints
```

## 2. Setup

```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux

pip install -r requirements.txt

# Seed sample data (creates SQLite db by default)
python seed_data.py

# Run the server
uvicorn app.main:app --reload
```

Then open:
- **Swagger docs:** http://127.0.0.1:8000/docs
- **Stats endpoint:** http://127.0.0.1:8000/api/dashboard/stats

## 3. Endpoints

| Method | Path                        | Description                              |
|--------|-----------------------------|-------------------------------------------|
| GET    | `/api/dashboard/stats`      | Total customers, active rentals today, operational vehicles |
| GET    | `/api/dashboard/customers`  | List all customers                        |
| GET    | `/api/dashboard/vehicles`   | List all vehicles                         |
| GET    | `/api/dashboard/rentals`    | List all rentals                          |
| GET    | `/health`                   | Health check                              |

Sample response from `/api/dashboard/stats`:
```json
{
  "total_customers": 10,
  "active_rentals_today": 2,
  "operational_vehicles": 6,
  "total_vehicles": 8,
  "date": "2026-07-06"
}
```

## 4. Connecting to the Shared MySQL Database

By default this uses SQLite (`driveflex_dashboard.db`) so it runs
immediately with zero config. To point it at the **same MySQL
database as your Django admin panel** (so both frameworks show
identical live stats):

1. Open `app/database.py`
2. Comment out the SQLite `DATABASE_URL` line
3. Uncomment the MySQL line and fill in your real credentials
   (same DB name/host/user/password your Django `settings.py` uses)
4. Table names already match Django's auto-generated names
   (`dashboard_customer`, `dashboard_vehicle`, `dashboard_rental`),
   so no migration is needed on the FastAPI side — it reads the
   exact same rows Django writes.

You can also set the connection via environment variable instead of
editing the file:
```bash
export DATABASE_URL="mysql+pymysql://root:your_password@localhost:3306/driveflex_hub"
uvicorn app.main:app --reload
```

## 5. Stats Logic (same rules as the Django dashboard)

- **Total Customers** = count of all rows in `dashboard_customer`
- **Active Rentals Today** = rentals with `status="active"` where
  `start_date <= today <= end_date`
- **Operational Vehicles** = vehicles with `status` in
  `("available", "rented")` — excludes maintenance / out-of-service

## 6. Notes

- CORS is currently wide open (`allow_origins=["*"]`) for easy testing
  with your Vue.js frontend — restrict this to your actual frontend
  URL before deploying.
- `Base.metadata.create_all()` in `main.py` is a safe no-op if Django
  migrations already created the tables — it only creates what's
  missing.
