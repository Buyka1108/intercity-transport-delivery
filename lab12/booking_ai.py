
"""Intercity Carpooling request validation module."""

import math


def _is_valid_number(value: object) -> bool:
    """Check whether a value is a finite, non-negative number."""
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
    """Validate a passenger or cargo request for an intercity trip.

    A request is allowed only when the trip is OPEN, the route
    matches, and the requested capacity is valid and available.

    Args:
        request_type: PASSENGER or CARGO.
        trip_status: Current status of the trip.
        route_matched: Whether the requested route matches.
        available_seats: Number of remaining passenger seats.
        passenger_count: Number of passengers requesting a ride.
        available_weight: Remaining cargo capacity in kilograms.
        cargo_weight: Requested cargo weight in kilograms.

    Returns:
        True if the request satisfies all validation rules.
        False if any input or business condition is invalid.
    """
    if type(trip_status) is not str or trip_status != "OPEN":
        return False

    if type(request_type) is not str:
        return False

    if request_type not in ("PASSENGER", "CARGO"):
        return False

    if route_matched is not True:
        return False

    if type(available_seats) is not int or available_seats < 0:
        return False

    if type(passenger_count) is not int or passenger_count < 0:
        return False

    if not _is_valid_number(available_weight):
        return False

    if not _is_valid_number(cargo_weight):
        return False

    if request_type == "PASSENGER":
        return 0 < passenger_count <= available_seats

    return 0 < cargo_weight <= available_weight
