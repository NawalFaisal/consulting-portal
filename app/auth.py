import hashlib
import secrets

from fastapi import Depends, Header, HTTPException
from sqlalchemy.orm import Session

from .database import get_db
from .models import Admin

SALT = "consulting-portal"
SESSIONS = {}


def hash_password(password):
    return hashlib.sha256((SALT + password).encode()).hexdigest()


def create_session(admin_id):
    token = secrets.token_hex(16)
    SESSIONS[token] = admin_id
    return token


def get_current_admin(
    authorization: str | None = Header(None),
    db: Session = Depends(get_db),
) -> Admin:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "Not authenticated")

    admin_id = SESSIONS.get(authorization[7:])
    if admin_id is None:
        raise HTTPException(401, "Invalid session")

    admin = db.get(Admin, admin_id)
    if admin is None:
        raise HTTPException(401, "Invalid session")
    return admin