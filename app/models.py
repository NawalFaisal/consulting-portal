from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from .database import Base


class Service(Base):
    __tablename__ = "services"

    id = Column(Integer, primary_key=True)
    name = Column(String(120), nullable=False, unique=True)
    description = Column(Text, nullable=False)
    price = Column(String(50))


class Inquiry(Base):
    __tablename__ = "inquiries"

    id = Column(Integer, primary_key=True)
    company_name = Column(String(120), nullable=False)
    contact_name = Column(String(120), nullable=False)
    email = Column(String(120), nullable=False)
    message = Column(Text, nullable=False)
    status = Column(String(20), nullable=False, default="New")
    created_at = Column(DateTime, nullable=False, default=datetime.now)


class TimeSlot(Base):
    __tablename__ = "time_slots"

    id = Column(Integer, primary_key=True)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)
    is_booked = Column(Boolean, nullable=False, default=False)


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True)
    slot_id = Column(Integer, ForeignKey("time_slots.id"), nullable=False, unique=True)
    client_name = Column(String(120), nullable=False)
    company_name = Column(String(120), nullable=False)
    email = Column(String(120), nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.now)

    slot = relationship("TimeSlot")


class Admin(Base):
    __tablename__ = "admins"

    id = Column(Integer, primary_key=True)
    username = Column(String(60), nullable=False, unique=True)
    password_hash = Column(String(64), nullable=False)