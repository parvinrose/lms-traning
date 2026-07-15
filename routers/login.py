from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from jose import jwt
from sqlalchemy.orm import Session
from pydantic import BaseModel

from database import get_db
from models import User
from settings import JWT_SECRET_KEY, JWT_ALGORITHM


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


# Register schema
class RegisterRequest(BaseModel):
    username: str
    password: str


# Register API
@router.post("/register")
def register(
    user_data: RegisterRequest,
    db: Session = Depends(get_db)
):

    existing_user = (
        db.query(User)
        .filter(User.username == user_data.username)
        .first()
    )

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Username already exists"
        )

    new_user = User(
        username=user_data.username,
        password=user_data.password
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "message": "User registered successfully",
        "user": {
            "id": new_user.id,
            "username": new_user.username
        }
    }


# Login API
@router.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):

    user = (
        db.query(User)
        .filter(User.username == form_data.username)
        .first()
    )

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    if user.password != form_data.password:
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )


    payload = {
        "user_id": user.id,
        "username": user.username,
        "exp": datetime.now(timezone.utc)
        + timedelta(hours=1)
    }


    access_token = jwt.encode(
        payload,
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM
    )


    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "username": user.username
        }
    }