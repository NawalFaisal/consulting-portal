from datetime import datetime, timedelta

from app.models import TimeSlot

BOOKING = {
    "client_name": "Jane Doe",
    "company_name": "Acme Lithium",
    "email": "jane@acme.com",
}


def first_slot_id(client):
    return client.get("/slots").json()[0]["id"]


def test_open_slots_listed(client):
    r = client.get("/slots")
    assert r.status_code == 200
    assert len(r.json()) == 6


def test_booking_returns_201(client):
    r = client.post("/bookings", json=dict(BOOKING, slot_id=first_slot_id(client)))
    assert r.status_code == 201


def test_double_booking_returns_409_and_creates_nothing(client, admin_headers):
    slot_id = first_slot_id(client)
    assert client.post("/bookings", json=dict(BOOKING, slot_id=slot_id)).status_code == 201
    assert client.post("/bookings", json=dict(BOOKING, slot_id=slot_id)).status_code == 409

    bookings = client.get("/bookings", headers=admin_headers).json()
    assert sum(1 for b in bookings if b["slot_id"] == slot_id) == 1


def test_past_slot_returns_400(client, session_factory):
    db = session_factory()
    start = datetime.now() - timedelta(days=1)
    slot = TimeSlot(start_time=start, end_time=start + timedelta(hours=1))
    db.add(slot)
    db.commit()
    slot_id = slot.id
    db.close()

    r = client.post("/bookings", json=dict(BOOKING, slot_id=slot_id))
    assert r.status_code == 400