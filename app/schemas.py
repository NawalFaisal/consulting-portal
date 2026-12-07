from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ServiceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str
    price: str | None = None


class InquiryCreate(BaseModel):
    company_name: str
    contact_name: str
    email: str
    message: str


class InquiryUpdate(BaseModel):
    status: str


class InquiryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    company_name: str
    contact_name: str
    email: str
    message: str
    status: str
    created_at: datetime


class SlotOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    start_time: datetime
    end_time: datetime


class BookingCreate(BaseModel):
    slot_id: int
    client_name: str
    company_name: str
    email: str


class BookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    slot_id: int
    client_name: str
    company_name: str
    email: str
    created_at: datetime
    slot: SlotOut | None = None


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenOut(BaseModel):
    token: str