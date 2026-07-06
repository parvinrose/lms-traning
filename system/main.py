# system/main.py

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy import create_engine, Column, Integer, String, Boolean, ForeignKey, Text
from sqlalchemy.orm import sessionmaker, declarative_base, relationship, Session
from pydantic import BaseModel, EmailStr
from typing import List
from jose import JWTError, jwt
from datetime import datetime, timedelta
from fastapi import FastAPI, HTTPException, File, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, Column, Integer, String, Boolean, Float, Date, ForeignKey, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from datetime import datetime
from datetime import date

from pydantic import BaseModel
from datetime import datetime
from fastapi.responses import PlainTextResponse
import traceback
from sqlalchemy import (
    create_engine, Column, Integer, String, Date, DateTime,
    Time, Boolean, ForeignKey
)
from sqlalchemy.orm import sessionmaker, declarative_base, relationship, Session
import datetime
from sqlalchemy import func

from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from typing import Optional
from passlib.context import CryptContext






# ========================
# DATABASE SETUP
# ========================
DATABASE_URL = "sqlite:///./management.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ========================
# MODELS
# ========================

class Role(Base):
    __tablename__ = "roles"
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)
    role = Column(String)
    description = Column(String)  # Make sure this column exists



class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True)

    leave_applications = relationship(
        "LeaveApplication",
        back_populates="user",
        cascade="all, delete"
    )

Base = declarative_base()



class Employee(Base):
    __tablename__ = "employees"
    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    phone = Column(String)
    department = Column(String)
    designation = Column(String)
    status = Column(Boolean, default=True)
    role_id = Column(Integer, ForeignKey("roles.id"))

    role = relationship("Role")

    attendance = relationship("Attendance", back_populates="employee", cascade="all, delete-orphan")
    leave_balances = relationship("LeaveBalance", back_populates="employee", cascade="all, delete-orphan")


class LeaveType(Base):
    __tablename__ = "leave_types"

    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)
    max_days = Column(Integer, default=0)



class LeaveApplication(Base):
    __tablename__ = "leave_applications"

    id = Column(Integer, primary_key=True)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    leave_type_id = Column(
        Integer,
        ForeignKey("leave_types.id"),  # ✅ THIS WAS MISSING
        nullable=False
    )

    from_date = Column(Date)
    to_date = Column(Date)
    status = Column(String, default="PENDING")

    user = relationship("User")
    leave_type = relationship("LeaveType")



class LeaveBalance(Base):
    __tablename__ = "leave_balances"
    id = Column(Integer, primary_key=True)
    employee_id = Column(Integer, ForeignKey("employees.id"))
    leave_type = Column(String)
    total = Column(Integer, default=12)
    used = Column(Integer, default=0)

    employee = relationship("Employee", back_populates="leave_balances")



class Shift(Base):
    __tablename__ = "shifts"

    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True)
    start_time = Column(Time)
    end_time = Column(Time)
    grace_minutes = Column(Integer, default=0)

    attendances = relationship("Attendance", back_populates="shift")


class Attendance(Base):
    __tablename__ = "attendance"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer)
    date = Column(Date)
    check_in = Column(DateTime, nullable=True)
    check_out = Column(DateTime, nullable=True)
    status = Column(String, default="ABSENT")

    shift_id = Column(Integer, ForeignKey("shifts.id"))
    shift = relationship("Shift", back_populates="attendances")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True)
    actor_id = Column(Integer)
    action = Column(String)
    target = Column(String)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)




# Create tables
Base.metadata.create_all(bind=engine)

# ========================
# Pydantic Schemas
# ========================

class UserCreate(BaseModel):
    first_name: str
    last_name: str | None = None
    email: EmailStr

class Token(BaseModel):
    access_token: str
    token_type: str



class UserOut(BaseModel):
    id: int
    first_name: str
    last_name: str | None
    email: EmailStr


class EmployeeBase(BaseModel):
    full_name: str
    email: EmailStr
    phone: str
    department: str
    designation: str

class EmployeeCreate(EmployeeBase):
    role_id: int

class EmployeeUpdate(EmployeeBase):
    status: bool
    role_id: int

class EmployeeOut(EmployeeBase):
    id: int
    status: bool
    role: str


class LeaveTypeCreate(BaseModel):
    name: str
    max_per_year: int


class LeaveApplyCreate(BaseModel):
    user_id: int
    leave_type_id: int
    start_date: date
    end_date: date
    reason: str

    class Config:
        orm_mode = True

class LeaveApplyRequest(BaseModel):
    user_id: int
    leave_type_id: int
    start_date: date
    end_date: date
    reason: str


class LeaveApply(BaseModel):
    user_id: int
    leave_type_id: int
    start_date: date
    end_date: date
    reason: str | None = None




# ========================
# AUTHENTICATION (JWT)
# ========================
SECRET_KEY = "your-secret-key"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# Simple in-memory users for demo
fake_users_db = {
    "admin": {"username": "admin", "password": "admin123", "role": "Admin"},
    "manager": {"username": "manager", "password": "manager123", "role": "Manager"},
    "staff": {"username": "staff", "password": "staff123", "role": "Staff"},
}

def authenticate_user(username: str, password: str):
    user = fake_users_db.get(username)
    if not user or user["password"] != password:
        return None
    return user

def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        role: str = payload.get("role")
        if username is None or role is None:
            raise credentials_exception
        return {"username": username, "role": role}
    except JWTError:
        raise credentials_exception

def require_role(roles: List[str]):
    def role_checker(current_user: dict = Depends(get_current_user)):
        if current_user["role"] not in roles:
            raise HTTPException(status_code=403, detail="Operation not permitted")
        return current_user
    return role_checker

# ========================
# FASTAPI APP
# ========================
app = FastAPI(title="HRMS Management System")

# ========================
# AUTH ENDPOINT
# ========================

# ============================
# Token Endpoint
# ============================

@app.post("/token")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = authenticate_user(db, email=form_data.username, password=form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_access_token(data={"sub": user.email, "role": user.role})
    return {"access_token": access_token, "token_type": "bearer"}


# ========================
# EMPLOYEE ENDPOINTS
# ========================

@app.post("/users/", response_model=UserOut)
def create_user(data: UserCreate, db: Session = Depends(get_db)):

    existing = db.query(User).filter(User.email == data.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already exists")

    user = User(
        first_name=data.first_name,
        last_name=data.last_name,
        email=data.email
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user


@app.get("/users/", response_model=list[UserOut])
def list_users(db: Session = Depends(get_db)):
    return db.query(User).all()


@app.get("/users/{user_id}", response_model=UserOut)
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@app.delete("/users/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    db.delete(user)
    db.commit()

    return {"message": "User deleted successfully"}



# Read Employees
@app.get("/employees/", response_model=List[EmployeeOut])
def read_employees(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    if current_user["role"] == "Admin":
        employees = db.query(Employee).all()
    elif current_user["role"] == "Manager":
        employees = db.query(Employee).all()  # can filter assigned employees
    else:  # Staff
        employees = db.query(Employee).filter(Employee.email == current_user["username"]).all()
    return [
        EmployeeOut(
            id=e.id,
            full_name=e.full_name,
            email=e.email,
            phone=e.phone,
            department=e.department,
            designation=e.designation,
            status=e.status,
            role=e.role.name if e.role else ""
        ) for e in employees
    ]

# Create Employee
@app.post("/employees/", response_model=EmployeeOut, dependencies=[Depends(require_role(["Admin"]))])
def create_employee(emp: EmployeeCreate, db: Session = Depends(get_db)):
    existing = db.query(Employee).filter(Employee.email == emp.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Employee with this email already exists")
    db_emp = Employee(**emp.dict())
    db.add(db_emp)
    db.commit()
    db.refresh(db_emp)
    return EmployeeOut(
        id=db_emp.id,
        full_name=db_emp.full_name,
        email=db_emp.email,
        phone=db_emp.phone,
        department=db_emp.department,
        designation=db_emp.designation,
        status=db_emp.status,
        role=db_emp.role.name if db_emp.role else ""
    )

# Update Employee
@app.put("/employees/{emp_id}", response_model=EmployeeOut)
def update_employee(emp_id: int, emp: EmployeeUpdate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    db_emp = db.query(Employee).filter(Employee.id == emp_id).first()
    if not db_emp:
        raise HTTPException(status_code=404, detail="Employee not found")
    if current_user["role"] == "Staff":
        raise HTTPException(status_code=403, detail="Operation not permitted")
    for key, value in emp.dict().items():
        setattr(db_emp, key, value)
    db.commit()
    db.refresh(db_emp)
    return EmployeeOut(
        id=db_emp.id,
        full_name=db_emp.full_name,
        email=db_emp.email,
        phone=db_emp.phone,
        department=db_emp.department,
        designation=db_emp.designation,
        status=db_emp.status,
        role=db_emp.role.name if db_emp.role else ""
    )

# Deactivate Employee
@app.delete("/employees/{emp_id}", response_model=EmployeeOut, dependencies=[Depends(require_role(["Admin"]))])
def deactivate_employee(emp_id: int, db: Session = Depends(get_db)):
    db_emp = db.query(Employee).filter(Employee.id == emp_id).first()
    if not db_emp:
        raise HTTPException(status_code=404, detail="Employee not found")
    db_emp.status = False
    db.commit()
    db.refresh(db_emp)
    return EmployeeOut(
        id=db_emp.id,
        full_name=db_emp.full_name,
        email=db_emp.email,
        phone=db_emp.phone,
        department=db_emp.department,
        designation=db_emp.designation,
        status=db_emp.status,
        role=db_emp.role.name if db_emp.role else ""
    )



# ----------------------
# Show real error for debugging
# ----------------------
@app.exception_handler(Exception)
async def all_exception_handler(request, exc):
    return PlainTextResponse(str(traceback.format_exc()), status_code=500)


# 1️⃣ Create Leave Type

@app.post("/leave-types/")
def create_leave_type(data: LeaveTypeCreate, db: Session = Depends(get_db)):

    # Remove duplicate check to allow creating any leave type
    leave_type = LeaveType(
        name=data.name,
        max_per_year=data.max_per_year
    )

    db.add(leave_type)
    db.commit()
    db.refresh(leave_type)

    return leave_type

# 2️⃣ Apply Leave

@app.post("/apply-leave/")
def apply_leave(data: LeaveApplyCreate, db: Session = Depends(get_db)):

    user = db.query(User).filter(User.id == data.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    leave_type = db.query(LeaveType).filter(LeaveType.id == data.leave_type_id).first()
    if not leave_type:
        raise HTTPException(status_code=404, detail="Leave type not found")

    leave = LeaveApplication(
        user_id=data.user_id,
        leave_type_id=data.leave_type_id,
        start_date=data.start_date,
        end_date=data.end_date,
        reason=data.reason,
        status="PENDING"
    )

    db.add(leave)
    db.commit()
    db.refresh(leave)

    return leave



# 3️⃣ Approve Leave

@app.post("/leave/approve/{application_id}")
def approve_leave(application_id: int, db: Session = Depends(get_db)):
    application = db.query(LeaveApplication).filter(
        LeaveApplication.id == application_id
    ).first()

    if not application:
        raise HTTPException(status_code=404, detail="Leave application not found")

    user_balance = application.user.leave_balance  # now works!

    if not user_balance:
        raise HTTPException(status_code=404, detail="Leave balance not found")

    days = (application.end_date - application.start_date).days + 1

    leave_type_name = application.leave_type.name.lower()

    if leave_type_name == "annual":
        if user_balance.annual < days:
            raise HTTPException(status_code=400, detail="Insufficient annual leave")
        user_balance.annual -= days

    elif leave_type_name == "sick":
        if user_balance.sick < days:
            raise HTTPException(status_code=400, detail="Insufficient sick leave")
        user_balance.sick -= days

    else:
        raise HTTPException(status_code=400, detail="Unsupported leave type")

    application.status = "APPROVED"
    db.commit()
    db.refresh(application)
    db.refresh(user_balance)

    return {"message": "Leave approved successfully"}


# 4️⃣ Reject Leave
@app.post("/leave/reject/{leave_id}")
def reject_leave(leave_id: int, db=Depends(get_db)):

    application = db.query(LeaveApplication).filter(LeaveApplication.id == leave_id).first()

    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    application.status = "REJECTED"
    db.commit()

    return {"message": "Leave rejected"}


# 5️⃣ Leave Balance
@app.get("/leave/balance/{user_id}")
def get_balance(user_id: int, db=Depends(get_db)):

    balances = db.query(LeaveBalance).filter(LeaveBalance.user_id == user_id).all()

    return balances


# ========================
# HOME ENDPOINT
# ========================
@app.get("/")
def home():
    return {"message": "HRMS Management System is running"}



# =====================================================
# ADMIN CONFIGURATION ENDPOINTS
# =====================================================

# 1️⃣ Add Role
@app.post("/admin/roles")
def create_role(name: str, db: Session = Depends(get_db)):
    if db.query(Role).filter(Role.name == name).first():
        raise HTTPException(status_code=400, detail="Role already exists")
    role = Role(name=name)
    db.add(role)
    db.commit()
    db.refresh(role)
    return {"id": role.id, "name": role.name}


# 2️⃣ Add Employee

@app.post("/admin/employees")
def create_employee(name: str, role: str, db: Session = Depends(get_db)):
    # 1️⃣ Get the role from DB
    db_role = db.query(Role).filter(Role.name == role.upper()).first()
    if not db_role:
        raise HTTPException(status_code=400, detail="Invalid role")

    # 2️⃣ Generate unique email
    base_email = name.replace(" ", "").lower()
    email = f"{base_email}@company.com"
    counter = 1
    while db.query(Employee).filter(Employee.email == email).first():
        email = f"{base_email}{counter}@company.com"
        counter += 1

    # 3️⃣ Create employee
    emp = Employee(
        full_name=name,
        email=email,
        role_id=db_role.id
    )
    db.add(emp)
    db.commit()
    db.refresh(emp)

    # 4️⃣ Auto-create leave balance (ensure table & column exist!)
    leave = LeaveBalance(
        employee_id=emp.id,
        leave_type="ANNUAL",
        total=12,
        used=0
    )
    db.add(leave)
    db.commit()

    return {
        "id": emp.id,
        "full_name": emp.full_name,
        "role": db_role.name,
        "email": emp.email,
        "status": "created"
    }

# Create Shift
@app.post("/admin/shifts")
def create_shift(
    name: str,
    start_time: str,
    end_time: str,
    grace_minutes: int = 0,
    db: Session = Depends(get_db)
):
    try:
        start = datetime.strptime(start_time, "%I:%M %p").time()
        end = datetime.strptime(end_time, "%I:%M %p").time()
    except ValueError:
        raise HTTPException(status_code=400, detail="Time format must be HH:MM AM/PM")

    shift = Shift(
        name=name,
        start_time=start,
        end_time=end,
        grace_minutes=grace_minutes
    )
    db.add(shift)
    db.commit()
    db.refresh(shift)

    return {
        "message": "Shift created successfully",
        "shift_id": shift.id
    }



def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.username == token).first()
    if not user:
        raise HTTPException(status_code=401, detail="Invalid token")
    return user


def require_roles(*roles):
    def checker(user: User = Depends(get_current_user)):
        if user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
        return user
    return checker

# -------------------------------------------------
# LMS API (STUB – READY FOR REAL INTEGRATION)
# -------------------------------------------------
def lms_get_leave_balance(user_id: int):
    # Replace with real LMS API call
    return {"casual": 5, "sick": 3}


def lms_update_leave(user_id: int, leave_type: str):
    # Replace with real LMS API call
    return True

# -------------------------------------------------
# AUDIT LOGGER
# -------------------------------------------------
def log_action(db: Session, actor_id: int, action: str, target: str):
    db.add(
        AuditLog(
            actor_id=actor_id,
            action=action,
            target=target
        )
    )
    db.commit()

# -------------------------------------------------
# ATTENDANCE APIs
# -------------------------------------------------
@app.post("/attendance/checkin")
def check_in(
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("EMPLOYEE"))
):
    today = date.today()

    record = (
        db.query(Attendance)
        .filter(Attendance.user_id == user.id, Attendance.date == today)
        .first()
    )

    if record and record.check_in:
        raise HTTPException(400, "Already checked in")

    if not record:
        record = Attendance(
            user_id=user.id,
            date=today,
            check_in=datetime.utcnow()
        )
        db.add(record)
    else:
        record.check_in = datetime.utcnow()

    db.commit()
    log_action(db, user.id, "CHECK_IN", f"attendance:{today}")

    return {"message": "Checked in successfully"}


@app.post("/attendance/checkout")
def check_out(
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("EMPLOYEE"))
):
    today = date.today()

    record = (
        db.query(Attendance)
        .filter(Attendance.user_id == user.id, Attendance.date == today)
        .first()
    )

    if not record or not record.check_in:
        raise HTTPException(400, "Check-in required")

    if record.check_out:
        raise HTTPException(400, "Already checked out")

    record.check_out = datetime.utcnow()
    db.commit()

    log_action(db, user.id, "CHECK_OUT", f"attendance:{today}")

    return {"message": "Checked out successfully"}

# -------------------------------------------------
# REPORTS (HR / ADMIN)
# -------------------------------------------------
@app.get("/attendance/report")
def attendance_report(
    month: int,
    year: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("HR", "ADMIN"))
):
    records = (
        db.query(Attendance)
        .filter(
            func.strftime("%m", Attendance.date) == f"{month:02}",
            func.strftime("%Y", Attendance.date) == str(year)
        )
        .all()
    )

    return records


@app.get("/attendance/analytics")
def attendance_analytics(
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("HR", "ADMIN"))
):
    total = db.query(Attendance).count()
    absents = db.query(Attendance).filter(Attendance.status == "ABSENT").count()
    late = db.query(Attendance).filter(
        Attendance.check_in > func.datetime(Attendance.date, "+10 minutes")
    ).count()

    return {
        "total_records": total,
        "absenteeism": absents,
        "late_entries": late
    }

# -------------------------------------------------
# AUDIT LOG VIEW
# -------------------------------------------------
@app.get("/audit/logs")
def audit_logs(
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("ADMIN"))
):
    return db.query(AuditLog).order_by(AuditLog.timestamp.desc()).all()
