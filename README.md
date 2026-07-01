# Branch Management Module

Two matching implementations sharing one MySQL `branches` table — same pattern as DriveFlex Hub.

## 1. Django Admin Panel (`django_admin/`)

This is now a **complete, runnable Django project** (not just an app):
```
django_admin/
├── manage.py
├── core/               ← project (settings.py, urls.py, wsgi.py, asgi.py)
├── templates/base.html ← shared Bootstrap layout
└── branches/            ← the app (models.py, forms.py, views.py, urls.py, admin.py, templates)
```

Setup:
1. `cd django_admin`
2. Install deps: `pip install django mysqlclient`
   (if you don't have MySQL locally, open `core/settings.py` and swap the `DATABASES` block to the commented-out sqlite3 one instead)
3. Update the MySQL credentials in `core/settings.py` (`NAME`, `USER`, `PASSWORD`, `HOST`) to match your DB — same DB the FastAPI app below uses.
4. Create an admin/staff login:
   ```bash
   python manage.py createsuperuser
   ```
   (migrations are already included in `branches/migrations/0001_initial.py`, but if you change the model, re-run `python manage.py makemigrations branches`)
5. Apply migrations:
   ```bash
   python manage.py migrate
   ```
6. Run the server:
   ```bash
   python manage.py runserver
   ```
7. Visit `http://127.0.0.1:8000/` — it redirects to `/branches/`. Since views use `@login_required`, log in at `/admin/login/` first with the superuser you created.

## 2. FastAPI (`fastapi_app/`)

Files: `database.py`, `models.py`, `schemas.py`, `router.py`, `main.py`.

Setup:
1. Update `DATABASE_URL` in `database.py` with your real MySQL credentials — point it at the **same database** Django uses so both apps share the `branches` table.
2. Install deps: `pip install fastapi uvicorn sqlalchemy pymysql`
3. Run: `uvicorn fastapi_app.main:app --reload`
4. Endpoints (see Swagger at `/docs`):
   - `GET /branches/` — list all
   - `GET /branches/{id}` — get one
   - `POST /branches/` — create
   - `PUT /branches/{id}` — update
   - `DELETE /branches/{id}` — delete

## Validation
- Branch name and city cannot be empty — enforced in Django's `BranchForm.clean_branch_name()` and FastAPI's `schemas.py` validators.

## Acceptance Criteria Coverage
- ✅ Create branch (Django form + FastAPI POST)
- ✅ Edit branch (Django update view + FastAPI PUT)
- ✅ Delete with confirmation (Django confirm template + FastAPI DELETE)
- ✅ List all branches in a table (Django `branch_list.html`)
