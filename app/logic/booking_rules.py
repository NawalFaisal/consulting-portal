from datetime import datetime


class PastSlotError(Exception):
    pass


class SlotConflictError(Exception):
    pass


def ensure_bookable(start_time: datetime, is_booked: bool, now: datetime) -> None:
    if start_time <= now:
        raise PastSlotError("Cannot book a time slot in the past")
    if is_booked:
        raise SlotConflictError("This time slot is already booked")