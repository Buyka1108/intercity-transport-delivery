
"""Unit tests for Intercity Carpooling request validation."""

import unittest
from decimal import Decimal
from fractions import Fraction

from booking_ai import request_allowed


class TestRequestAllowed(unittest.TestCase):
    """Test passenger and cargo request validation."""

    def test_valid_passenger(self):
        self.assertTrue(
            request_allowed("PASSENGER", "OPEN", True, 4, 2)
        )

    def test_valid_cargo(self):
        self.assertTrue(
            request_allowed(
                "CARGO", "OPEN", True,
                available_weight=30,
                cargo_weight=12.5,
            )
        )

    def test_passenger_exact_capacity(self):
        self.assertTrue(
            request_allowed("PASSENGER", "OPEN", True, 3, 3)
        )

    def test_cargo_exact_capacity(self):
        self.assertTrue(
            request_allowed(
                "CARGO", "OPEN", True,
                available_weight=20,
                cargo_weight=20,
            )
        )

    def test_minimum_passenger(self):
        self.assertTrue(
            request_allowed("PASSENGER", "OPEN", True, 1, 1)
        )

    def test_small_positive_cargo(self):
        self.assertTrue(
            request_allowed(
                "CARGO", "OPEN", True,
                available_weight=1,
                cargo_weight=0.001,
            )
        )

    def test_insufficient_seats(self):
        self.assertFalse(
            request_allowed("PASSENGER", "OPEN", True, 2, 3)
        )

    def test_excess_cargo_weight(self):
        self.assertFalse(
            request_allowed(
                "CARGO", "OPEN", True,
                available_weight=10,
                cargo_weight=10.01,
            )
        )

    def test_zero_available_seats(self):
        self.assertFalse(
            request_allowed("PASSENGER", "OPEN", True, 0, 1)
        )

    def test_zero_available_weight(self):
        self.assertFalse(
            request_allowed(
                "CARGO", "OPEN", True,
                available_weight=0,
                cargo_weight=1,
            )
        )

    def test_invalid_trip_status(self):
        for value in (
            "CLOSED", "CANCELLED", "COMPLETED",
            "open", "", None, True, 1, [],
        ):
            with self.subTest(value=value):
                self.assertFalse(
                    request_allowed("PASSENGER", value, True, 4, 1)
                )

    def test_invalid_request_type(self):
        for value in (
            "UNKNOWN", "passenger", "", None, True, 1, [],
        ):
            with self.subTest(value=value):
                self.assertFalse(
                    request_allowed(value, "OPEN", True, 4, 1)
                )

    def test_invalid_route_matched(self):
        for value in (False, None, 1, 1.0, "True", [], {}):
            with self.subTest(value=value):
                self.assertFalse(
                    request_allowed("PASSENGER", "OPEN", value, 4, 1)
                )

    def test_invalid_passenger_count(self):
        for value in (
            0, -1, None, "2", True, False,
            1.5, 2.0, float("nan"), float("inf"),
            2 + 1j, Decimal("2"), Fraction(2, 1), [],
        ):
            with self.subTest(value=value):
                self.assertFalse(
                    request_allowed("PASSENGER", "OPEN", True, 4, value)
                )

    def test_invalid_available_seats(self):
        for value in (
            -1, None, "4", True, False,
            4.0, float("nan"), float("inf"), [],
        ):
            with self.subTest(value=value):
                self.assertFalse(
                    request_allowed("PASSENGER", "OPEN", True, value, 1)
                )

    def test_invalid_cargo_weight(self):
        for value in (
            0, -1, -0.5, None, "10", True, False,
            float("nan"), float("inf"), float("-inf"),
            2 + 1j, Decimal("2"), Fraction(1, 2), [],
        ):
            with self.subTest(value=value):
                self.assertFalse(
                    request_allowed(
                        "CARGO", "OPEN", True,
                        available_weight=30,
                        cargo_weight=value,
                    )
                )

    def test_invalid_available_weight(self):
        for value in (
            -1, None, "30", True, False,
            float("nan"), float("inf"), float("-inf"),
            2 + 1j, Decimal("30"), [],
        ):
            with self.subTest(value=value):
                self.assertFalse(
                    request_allowed(
                        "CARGO", "OPEN", True,
                        available_weight=value,
                        cargo_weight=1,
                    )
                )

    def test_large_integer_weight(self):
        self.assertTrue(
            request_allowed(
                "CARGO", "OPEN", True,
                available_weight=10**1000,
                cargo_weight=10**999,
            )
        )

    def test_invalid_unused_parameter(self):
        self.assertFalse(
            request_allowed(
                "PASSENGER", "OPEN", True, 4, 1,
                cargo_weight=None,
            )
        )

        self.assertFalse(
            request_allowed(
                "CARGO", "OPEN", True,
                available_seats=True,
                available_weight=30,
                cargo_weight=10,
            )
        )


if __name__ == "__main__":
    unittest.main()
