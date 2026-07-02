# backend-fastapi

JWT auth API. Reads/writes the SAME `accounts_user` table Django creates — does not run migrations.

Flat file layout (no subpackages):
- `main.py` — app entrypoint, mounts the router, CORS
- `database.py` — SQLAlchemy engine/session pointed at the shared MySQL DB
- `models.py` — SQLAlchemy `User` model mapped onto `accounts_user`
- `schemas.py` — Pydantic request/response models
- `auth.py` — password hashing (Django-compatible), JWT creation/validation
- `routers.py` — `/auth/register`, `/auth/login`, `/auth/me` endpoints

## Manual setup (no Docker)

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp ../.env.example ../.env    # or export MYSQL_* / JWT_SECRET_KEY yourself
uvicorn main:app --reload --port 8001
```

Docs: http://localhost:8001/docs

Endpoints:
- `POST /auth/register` — create a user (defaults to role=customer)
- `POST /auth/login` — OAuth2 form login (`username`=email, `password`), returns JWT
- `GET /auth/me` — current user from Bearer token
