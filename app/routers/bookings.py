from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..auth import get_current_admin
from ..database import get_db
from ..logic.booking_rules import PastSlotError, SlotConflictError, ensure_bookable
from ..models import Booking, TimeSlot
from ..schemas import BookingCreate, BookingOut, SlotOut

router = APIRouter()


@router.get("/slots", response_model=list[SlotOut])
def list_open_slots(db: Session = Depends(get_db)):
    return (
        db.query(TimeSlot)
        .filter(TimeSlot.is_booked.is_(False), TimeSlot.start_time > datetime.now())
        .order_by(TimeSlot.start_time)
        .all()
    )


@router.post("/bookings", response_model=BookingOut, status_code=201)
def create_booking(payload: BookingCreate, db: Session = Depends(get_db)):
    slot = db.get(TimeSlot, payload.slot_id)
    if slot is None:
        raise HTTPException(404, "Time slot not found")

    try:
        ensure_bookable(slot.start_time, slot.is_booked, datetime.now())
    except PastSlotError as e:
        raise HTTPException(400, str(e))
    except SlotConflictError as e:
        raise HTTPException(409, str(e))

    booking = Booking(**payload.model_dump())
    slot.is_booked = True
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking


@router.get("/bookings", response_model=list[BookingOut])
def list_bookings(db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    return db.query(Booking).order_by(Booking.created_at.desc()).all()