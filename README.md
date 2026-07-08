# DriveFlex Hub — Customer Rental Dashboard API

Secured FastAPI endpoint (`GET /user/rentals`) that lets authenticated
customers view their own rental bookings, grouped by status, with
vehicle and branch details joined in.

---

## 1. Folder Structure

```
driveflex_rental_dashboard_api/
├── requirements.txt
├── seed_data.py                  # sample customers/branches/vehicles/rentals
└── app/
    ├── main.py                    # FastAPI entrypoint
    ├── settings.py                  # centralized config, plain Python variables (Django-style)
    ├── database.py                 # SQLAlchemy engine/session
    ├── models.py                   # Customer, Branch, Vehicle, Rental
    ├── schemas.py                  # Pydantic request/response schemas
    ├── auth.py                     # password hashing, JWT, get_current_customer
    └── routers/
        ├── auth.py                  # POST /auth/register, POST /auth/login
        └── rentals.py                # GET /user/rentals (the main deliverable)
```

## 2. Setup

```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux

pip install -r requirements.txt

python seed_data.py           # creates 2 sample customers + rentals
uvicorn app.main:app --reload
```

Server runs at **http://127.0.0.1:8000** — Swagger docs at `/docs`.

### Sample login credentials (from seed_data.py)
| Email | Password | Rentals |
|---|---|---|
| arun@example.com | password123 | 4 rentals — one Booked, one Active, one Completed, one Cancelled |
| priya@example.com | password123 | 1 rental — used to verify Arun can never see Priya's data and vice versa |

## 3. Testing in Postman (or Swagger `/docs`)

**Step 1 — Log in to get a JWT:**
```
POST http://127.0.0.1:8000/auth/login
Content-Type: application/x-www-form-urlencoded

username=arun@example.com
password=password123
```
Response:
```json
{ "access_token": "eyJhbGciOi...", "token_type": "bearer" }
```

**Step 2 — Call the secured endpoint:**
```
GET http://127.0.0.1:8000/user/rentals
Authorization: Bearer eyJhbGciOi...
```

**In Postman:** Authorization tab → Type: `Bearer Token` → paste the
`access_token` value.

## 4. Example Response

```json
{
  "total_rentals": 4,
  "booked": [
    {
      "rental_id": 1,
      "vehicle": { "make": "Maruti", "model": "Swift", "vehicle_type": "Hatchback", "license_plate": "TN37AB1234" },
      "branch": { "name": "Coimbatore Main Branch", "city": "Coimbatore", "address": "123 RS Puram, Coimbatore" },
      "start_date": "2026-07-11",
      "end_date": "2026-07-14",
      "total_cost": 4500.0,
      "status": "Booked",
      "created_at": "2026-07-07T04:46:38.237719"
    }
  ],
  "active": [ /* ... */ ],
  "completed": [ /* ... */ ],
  "cancelled": [ /* ... */ ],
  "message": null
}
```

For a customer with no rentals, `message` is instead
`"You have no rental bookings yet."` and all four lists are empty.

## 5. How Each Requirement Is Met

| Requirement | Implementation |
|---|---|
| Secured endpoint, customers only | `Depends(get_current_customer)` validates the JWT on every request |
| Only own rentals returned | Query filters `Rental.customer_id == current_customer.id` — verified in testing that a second customer never sees another's data |
| Vehicle + branch info included | `joinedload(Rental.vehicle)`, `joinedload(Rental.branch)` — single SQL query with `LEFT OUTER JOIN`, confirmed via query log (no N+1) |
| Sorted by latest booking / upcoming rental | Base query orders by `created_at DESC`; within each group, Booked is re-sorted soonest-first by `start_date`, Active by nearest `end_date` |
| Empty rental history handled | Returns `200` with empty lists + a `message` field, not an error |
| Invalid/expired JWT handled | `jwt.ExpiredSignatureError` → 401 "session has expired"; malformed/invalid token → 401 "could not validate credentials"; no token → 401 "Not authenticated" (FastAPI default) |
| Status grouping | Response has explicit `booked` / `active` / `completed` / `cancelled` arrays |

## 6. Verified Test Scenarios (run during development)

- ✅ No token → 401
- ✅ Invalid/garbage token → 401 with clear message
- ✅ Wrong password on login → 401
- ✅ Valid login + valid token → 200, correct rental data
- ✅ Rentals correctly grouped into all 4 status buckets
- ✅ Second customer (Priya) only sees her own 1 rental, never Arun's 4
- ✅ Brand-new customer with zero rentals → 200 with empty arrays + friendly message
- ✅ Query log confirms a single joined SQL query (no N+1 per rental)

## 7. Connecting to the Shared MySQL Database

Defaults to SQLite for zero-config testing. To point at your shared
`driveflex_hub` MySQL database:

1. Set the `DATABASE_URL` environment variable before running the app:
   ```bash
   export DATABASE_URL="mysql+pymysql://root:your_password@localhost:3306/driveflex_hub"
   uvicorn app.main:app --reload
   ```
   (Or just edit the default directly in `app/settings.py`.)
2. Adjust `app/models.py` table names / columns to match your existing
   Customer, Vehicle, Branch, and Rental tables from the other
   DriveFlex Hub modules if needed.

All configuration lives in `app/settings.py` — a simple, plain Python
file (Django-style: just module-level variables, no extra config
library). Each variable reads from an environment variable with a
sensible local-dev default via `os.getenv()`. Nothing else in the
codebase hardcodes config — `database.py`, `auth.py`, and `main.py`
all `import` from `settings`.

## 8. Configuration Reference (`app/settings.py`)

| Variable | Default | Purpose |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./driveflex_rentals.db` | DB connection string |
| `SECRET_KEY` | dev placeholder | JWT signing key — **change before deploying** |
| `ALGORITHM` | `HS256` | JWT signing algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | JWT expiry |
| `CORS_ORIGINS` | `*` | Comma-separated allowed origins, or `*` for all |
| `DEBUG` | `True` | FastAPI debug mode |

To override any value, set it as an environment variable before
starting the server, e.g.:
```bash
export SECRET_KEY="$(openssl rand -hex 32)"
export ACCESS_TOKEN_EXPIRE_MINUTES=30
uvicorn app.main:app --reload
```

## 9. Production Notes

- Set a real `SECRET_KEY` environment variable before deploying
  (`openssl rand -hex 32`) — the default in `settings.py` is a
  dev-only placeholder.
- `requirements.txt` pins `bcrypt==4.0.1` alongside `passlib==1.7.4` —
  newer bcrypt releases have a known compatibility issue with passlib's
  version-detection code.
