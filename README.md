# DriveFlex Hub — Admin Dashboard API (FastAPI)

FastAPI backend exposing the same key rental metrics and Chart.js-ready
chart data as the Django Admin Dashboard module.

---

## 1. Folder Structure

```
driveflex_admin_dashboard_v2_api/
├── requirements.txt
├── seed_data.py                # sample data across 6 months
└── app/
    ├── main.py                  # FastAPI entrypoint
    ├── settings.py                # centralized config, plain Python variables (Django-style)
    ├── database.py                 # SQLAlchemy engine/session
    ├── models.py                    # Branch, Customer, Vehicle, Rental
    ├── schemas.py                    # Pydantic response schemas
    └── routers/
        └── dashboard.py                # metrics + chart endpoints
```

## 2. Setup

```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux

pip install -r requirements.txt

python seed_data.py            # sample data spanning 6 months
uvicorn app.main:app --reload
```

Server runs at **http://127.0.0.1:8000** — Swagger docs at `/docs`.

## 3. Endpoints

| Method | Path | Returns |
|---|---|---|
| GET | `/api/dashboard/metrics` | Total Customers, Active Rentals Today, Operational Vehicles, Total Branches |
| GET | `/api/dashboard/revenue-chart` | Monthly revenue, last N months (Chart.js `labels`/`values` format) |
| GET | `/api/dashboard/category-chart` | Vehicle count grouped by category (Chart.js `labels`/`values` format) |
| GET | `/api/dashboard/overview` | All of the above combined in a single response |

### Example: `GET /api/dashboard/overview`

```json
{
  "metrics": {
    "total_customers": 10,
    "active_rentals_today": 2,
    "operational_vehicles": 8,
    "total_vehicles": 10,
    "total_branches": 3,
    "date": "2026-07-09"
  },
  "revenue_chart": {
    "labels": ["Jan 2026", "Feb 2026", "Mar 2026", "Apr 2026", "May 2026", "Jun 2026", "Jul 2026"],
    "values": [29071.97, 7246.81, 17662.77, 50266.97, 11433.04, 29034.3, 9924.06]
  },
  "category_chart": {
    "labels": ["SUV", "Hatchback", "Van", "Sedan", "Luxury"],
    "values": [4, 3, 1, 1, 1]
  }
}
```

This shape plugs directly into Chart.js on a Vue/React frontend:
```js
new Chart(ctx, {
  type: 'line',
  data: { labels: data.revenue_chart.labels, datasets: [{ data: data.revenue_chart.values }] }
})
```

## 4. Metrics & Chart Logic (`app/routers/dashboard.py`)

| Metric | Logic |
|---|---|
| Total Registered Customers | `count(Customer)` |
| Active Rentals Today | rentals with `status="Active"` and `start_date <= today <= end_date` |
| Operational Vehicles | vehicles with status in `(available, rented)` |
| Total Branches | `count(Branch)` |
| Monthly Revenue | sum of `total_cost` grouped by month of `start_date`, **excluding Cancelled rentals**, over the last `REVENUE_CHART_MONTHS` months (default 6). Grouped in Python (not SQL) so it works identically on SQLite and MySQL without dialect-specific date functions — months with zero rentals still appear with a 0 value. |
| Vehicle Category Distribution | `count(Vehicle)` grouped by `category` |

## 5. Verified During Development

- ✅ All endpoints return `200` with correctly shaped JSON
- ✅ Metrics cross-checked against direct DB queries — matched exactly
  (10 customers, 3 branches, 8/10 operational vehicles, 2 active rentals today)
- ✅ Revenue chart: 7 months present, cancelled rentals correctly excluded
- ✅ Category chart: counts match `GROUP BY category` exactly
  (SUV: 4, Hatchback: 3, Van: 1, Sedan: 1, Luxury: 1)
- ✅ `REVENUE_CHART_MONTHS` env var override confirmed working

## 6. Connecting to the Shared MySQL Database

Defaults to SQLite for zero-config testing. To point at your shared
`driveflex_hub` MySQL database:
```bash
export DATABASE_URL="mysql+pymysql://root:your_password@localhost:3306/driveflex_hub"
uvicorn app.main:app --reload
```
Table names (`dashboard_branch`, `dashboard_customer`,
`dashboard_vehicle`, `dashboard_rental`) already match the Django admin
dashboard module's auto-generated names, so both frameworks read/write
the same rows once pointed at the same database.

## 7. Configuration Reference (`app/settings.py`)

| Variable | Default | Purpose |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./driveflex_admin_dashboard.db` | DB connection string |
| `REVENUE_CHART_MONTHS` | `6` | How many months the revenue chart covers |
| `CORS_ORIGINS` | `*` | Comma-separated allowed origins, or `*` for all |
| `DEBUG` | `True` | FastAPI debug mode |

Override any value via environment variable before starting the server,
e.g. `export REVENUE_CHART_MONTHS=12`.
