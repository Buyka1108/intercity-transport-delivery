"""Intercity Carpooling request validation."""

import math

OPEN = "OPEN"
PASSENGER = "PASSENGER"
CARGO = "CARGO"


def _valid_count(value: object) -> bool:
    """Validate a non-negative integer count."""
    return type(value) is int and value >= 0


def _valid_weight(value: object) -> bool:
    """Validate a finite, non-negative weight."""
    if type(value) is int:
        return value >= 0

    if type(value) is float:
        return math.isfinite(value) and value >= 0

    return False


def request_allowed(
    request_type: str,
    trip_status: str,
    route_matched: bool,
    available_seats: int = 0,
    passenger_count: int = 0,
    available_weight: int | float = 0,
    cargo_weight: int | float = 0,
) -> bool:
    """Validate request eligibility without reserving capacity."""
    if type(trip_status) is not str or trip_status != OPEN:
        return False

    if type(request_type) is not str:
        return False

    if request_type not in (PASSENGER, CARGO):
        return False

    if route_matched is not True:
        return False

    if not _valid_count(available_seats):
        return False

    if not _valid_count(passenger_count):
        return False

    if not _valid_weight(available_weight):
        return False

    if not _valid_weight(cargo_weight):
        return False

    if request_type == PASSENGER:
        return 0 < passenger_count <= available_seats

    if request_type == CARGO:
        return 0 < cargo_weight <= available_weight

    return False