"""
auth.py
-------
Password hashing, JWT creation/validation, and the get_current_user
dependency used to secure /user/rentals.

SECRET_KEY, ALGORITHM, and token expiry all come from settings.py.
SECURITY NOTE: the default SECRET_KEY there is a placeholder for
local development/testing only. Before deploying, set a real secret
via the SECRET_KEY environment variable (e.g. `openssl rand -hex 32`).
"""

from datetime import datetime, timedelta, timezone

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from .database import get_db
from .models import Customer
from . import settings

SECRET_KEY = settings.SECRET_KEY
ALGORITHM = settings.ALGORITHM
ACCESS_TOKEN_EXPIRE_MINUTES = settings.ACCESS_TOKEN_EXPIRE_MINUTES

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def authenticate_customer(db: Session, email: str, password: str) -> Customer | None:
    customer = db.query(Customer).filter(Customer.email == email).first()
    if not customer or not verify_password(password, customer.hashed_password):
        return None
    return customer


credentials_exception = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Could not validate credentials. Please log in again.",
    headers={"WWW-Authenticate": "Bearer"},
)

expired_token_exception = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Your session has expired. Please log in again.",
    headers={"WWW-Authenticate": "Bearer"},
)


def get_current_customer(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> Customer:
    """
    Decodes and validates the JWT from the Authorization header,
    raising a 401 with a clear message for:
      - malformed/invalid tokens
      - expired tokens
      - tokens for a customer that no longer exists
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        customer_id: str | None = payload.get("sub")
        if customer_id is None:
            raise credentials_exception
    except jwt.ExpiredSignatureError:
        raise expired_token_exception
    except JWTError:
        raise credentials_exception

    customer = db.query(Customer).filter(Customer.id == int(customer_id)).first()
    if customer is None:
        raise credentials_exception
    if not customer.is_active:
        raise HTTPException(status_code=403, detail="This account has been deactivated.")

    return customer
