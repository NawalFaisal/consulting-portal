ALLOWED_STATUSES = ("New", "Contacted", "Won", "Lost")


class InvalidStatusError(Exception):
    pass


def validate_status(status: str) -> str:
    if status not in ALLOWED_STATUSES:
        raise InvalidStatusError("Status must be one of: " + ", ".join(ALLOWED_STATUSES))
    return status