from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..auth import create_session, hash_password
from ..database import get_db
from ..models import Admin
from ..schemas import LoginRequest, TokenOut

router = APIRouter()


@router.post("/auth/login", response_model=TokenOut)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    admin = db.query(Admin).filter(Admin.username == payload.username).first()
    if admin is None or admin.password_hash != hash_password(payload.password):
        raise HTTPException(401, "Invalid username or password")
    return TokenOut(token=create_session(admin.id))