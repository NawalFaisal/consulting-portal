from datetime import datetime, timedelta

import pytest

from app.logic.booking_rules import PastSlotError, SlotConflictError, ensure_bookable
from app.logic.inquiry_rules import InvalidStatusError, validate_status

NOW = datetime(2026, 12, 7, 12, 0)


def test_future_open_slot_is_bookable():
    ensure_bookable(NOW + timedelta(hours=2), is_booked=False, now=NOW)


def test_past_slot_rejected():
    with pytest.raises(PastSlotError):
        ensure_bookable(NOW - timedelta(hours=1), is_booked=False, now=NOW)


def test_booked_slot_rejected():
    with pytest.raises(SlotConflictError):
        ensure_bookable(NOW + timedelta(hours=2), is_booked=True, now=NOW)


def test_allowed_statuses():
    for status in ("New", "Contacted", "Won", "Lost"):
        assert validate_status(status) == status


def test_unknown_status_rejected():
    with pytest.raises(InvalidStatusError):
        validate_status("Cancelled")