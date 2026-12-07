from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..auth import get_current_admin
from ..database import get_db
from ..logic.inquiry_rules import InvalidStatusError, validate_status
from ..models import Inquiry
from ..schemas import InquiryCreate, InquiryOut, InquiryUpdate

router = APIRouter()


@router.post("/inquiries", response_model=InquiryOut, status_code=201)
def create_inquiry(payload: InquiryCreate, db: Session = Depends(get_db)):
    inquiry = Inquiry(**payload.model_dump())
    db.add(inquiry)
    db.commit()
    db.refresh(inquiry)
    return inquiry


@router.get("/inquiries", response_model=list[InquiryOut])
def list_inquiries(db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    return db.query(Inquiry).order_by(Inquiry.created_at.desc()).all()


@router.patch("/inquiries/{inquiry_id}", response_model=InquiryOut)
def update_status(
    inquiry_id: int,
    payload: InquiryUpdate,
    db: Session = Depends(get_db),
    admin=Depends(get_current_admin),
):
    try:
        validate_status(payload.status)
    except InvalidStatusError as e:
        raise HTTPException(400, str(e))

    inquiry = db.get(Inquiry, inquiry_id)
    if inquiry is None:
        raise HTTPException(404, "Inquiry not found")

    inquiry.status = payload.status
    db.commit()
    db.refresh(inquiry)
    return inquiry