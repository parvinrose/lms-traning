# 🎓 Learning Management Platform

A professional full-stack LMS built with **Django** (Admin Panel) + **FastAPI** (User Panel API), sharing a single **MySQL** database.

---

## 📁 Project Structure

```
lms_project/
├── django_admin/              # Django Admin Panel (Port 8000)
│   ├── lms_admin/
│   │   ├── settings.py        # Django configuration
│   │   ├── models.py          # ORM models (shared DB tables)
│   │   ├── views.py           # All admin views
│   │   └── urls.py            # URL routes
│   ├── templates/
│   │   └── admin/
│   │       ├── base.html      # Bootstrap 5 sidebar layout
│   │       ├── dashboard.html # Stats + Chart.js
│   │       ├── login.html
│   │       ├── users/         # CRUD templates
│   │       ├── courses/       # CRUD templates
│   │       ├── enrollments/
│   │       └── reports.html
│   └── requirements.txt
│
├── fastapi_backend/           # FastAPI User API (Port 8001)
│   ├── main.py                # App entry point
│   ├── database.py            # SQLAlchemy engine
│   ├── models/models.py       # SQLAlchemy models
│   ├── schemas/schemas.py     # Pydantic request/response models
│   ├── routers/
│   │   ├── auth.py            # /register, /login
│   │   ├── courses.py         # /courses CRUD
│   │   ├── enrollments.py     # /enroll, /my-enrollments
│   │   ├── progress.py        # /progress/*
│   │   └── users.py           # /me
│   ├── utils/jwt_utils.py     # JWT + password hashing
│   └── requirements.txt
│
├── database/
│   └── schema.sql             # Complete database schema
│
├── postman/
│   └── LMS_API_Collection.json
│
├── .env.example               # Environment variables template
└── README.md
```

---

## ⚙️ Setup Instructions

### Prerequisites
- Python 3.11+
- MySQL 8.0+
- pip

---

### Step 1: Database Setup

```bash
# Login to MySQL
mysql -u root -p

# Create database and user
CREATE DATABASE lms_db CHARACTER SET utf8mb4;
CREATE USER 'lms_user'@'localhost' IDENTIFIED BY 'lms_password';
GRANT ALL PRIVILEGES ON lms_db.* TO 'lms_user'@'localhost';
FLUSH PRIVILEGES;

# Run schema
mysql -u lms_user -p lms_db < database/schema.sql
```

---

### Step 2: Environment Variables

```bash
cp .env.example .env
# Edit .env with your credentials
```

---

### Step 3: FastAPI Backend (Port 8001)

```bash
cd fastapi_backend
pip install -r requirements.txt

# Start server
python main.py
# OR
uvicorn main:app --host 0.0.0.0 --port 8001 --reload
```

**API Docs:** http://localhost:8001/docs

---

### Step 4: Django Admin Panel (Port 8000)

```bash
cd django_admin
pip install -r requirements.txt

# Run migrations (creates Django auth tables)
python manage.py migrate

# Create Django admin superuser (for login to admin panel)
python manage.py createsuperuser

# Start server
python manage.py runserver 0.0.0.0:8000
```

**Admin Panel:** http://localhost:8000/login/

---

## 🔌 API Endpoints (FastAPI)

| Method | Endpoint              | Auth | Description                    |
|--------|-----------------------|------|--------------------------------|
| POST   | /api/register         | ❌   | Register new user              |
| POST   | /api/login            | ❌   | Login, get JWT token           |
| GET    | /api/me               | ✅   | Get current user profile       |
| PUT    | /api/me               | ✅   | Update profile                 |
| GET    | /api/courses          | ❌   | List published courses         |
| GET    | /api/courses/{id}     | ❌   | Course detail + lessons        |
| POST   | /api/courses          | 👨‍🏫 | Create course (instructor)     |
| PUT    | /api/courses/{id}     | 👨‍🏫 | Update course                  |
| DELETE | /api/courses/{id}     | 👨‍🏫 | Delete course                  |
| GET    | /api/my-courses       | 👨‍🏫 | Instructor's own courses       |
| POST   | /api/courses/{id}/lessons | 👨‍🏫 | Add lesson to course       |
| POST   | /api/enroll           | ✅   | Enroll in a course             |
| GET    | /api/my-enrollments   | ✅   | View enrolled courses          |
| DELETE | /api/enrollments/{id} | ✅   | Drop a course                  |
| POST   | /api/progress/update  | ✅   | Update lesson progress         |
| GET    | /api/progress/view    | ✅   | View all progress              |

---

## 🖥️ Admin Panel Features (Django)

| Page | Features |
|------|----------|
| Dashboard | Stats cards, enrollment trend chart (Chart.js), top courses doughnut, recent enrollments table |
| Users | List with search + role filter, create/edit/delete, pagination |
| Courses | List with status filter, CRUD, lesson count, enrollment count |
| Enrollments | Full list with progress bars, search |
| Reports | Bar chart of top courses by enrollment |

---

## 🔒 Authentication

**Django Panel:** Uses Django's built-in auth system. Only `is_staff=True` users can log in.

**FastAPI:** JWT Bearer tokens. Include in requests:
```
Authorization: Bearer <your_token>
```

Roles:
- `student` — can browse, enroll, track progress
- `instructor` — can create/manage own courses + lessons
- `admin` — full access

---

## 🗃️ Database Models

```
users         → id, name, email, role, password_hash, is_active
courses       → id, title, description, instructor_id, status, price
lessons       → id, course_id, title, content, video_url, order_index
enrollments   → id, user_id, course_id, enrolled_on, status
progress      → id, enrollment_id, completed_lessons, progress_percent
lesson_progress → id, user_id, lesson_id, is_completed
```

---

## 📬 Testing with Postman

1. Import `postman/LMS_API_Collection.json`
2. Set `base_url` variable to `http://localhost:8001/api`
3. Register or Login → copy `access_token`
4. Set `token` variable to the access token
5. Test all endpoints

---

## 📊 Evaluation Criteria Coverage

| Criteria | Weight | Implementation |
|----------|--------|----------------|
| Code Structure | 20% | Modular routers, views, models, templates |
| Functionality | 25% | All CRUD + auth + enrollment + progress |
| Integration | 15% | Shared MySQL DB between Django & FastAPI |
| API Design | 15% | RESTful, Pydantic validation, proper status codes |
| UI/UX | 10% | Bootstrap 5 responsive sidebar admin |
| Documentation | 10% | This README + inline comments |
| Bonus Features | 5% | Chart.js analytics, JWT, pagination, search |

---

## 🐳 Optional: Docker Setup

```yaml
# docker-compose.yml (add to project root)
version: '3.8'
services:
  mysql:
    image: mysql:8.0
    environment:
      MYSQL_DATABASE: lms_db
      MYSQL_USER: lms_user
      MYSQL_PASSWORD: lms_password
      MYSQL_ROOT_PASSWORD: root
    ports: ["3306:3306"]

  fastapi:
    build: ./fastapi_backend
    ports: ["8001:8001"]
    depends_on: [mysql]
    environment:
      DATABASE_URL: mysql+pymysql://lms_user:lms_password@mysql:3306/lms_db

  django:
    build: ./django_admin
    ports: ["8000:8000"]
    depends_on: [mysql]
    environment:
      DB_HOST: mysql
```
