"""Regression tests for reviewed Carpooling validation."""

import unittest

from booking import request_allowed
import test_booking_ai


class TestReviewedBooking(unittest.TestCase):
    """Additional tests for the reviewed implementation."""

    def test_fractional_passenger(self):
        self.assertFalse(
            request_allowed("PASSENGER", "OPEN", True, 3, 1.5)
        )

    def test_boolean_passenger(self):
        self.assertFalse(
            request_allowed("PASSENGER", "OPEN", True, 3, True)
        )

    def test_string_route(self):
        self.assertFalse(
            request_allowed("PASSENGER", "OPEN", "False", 3, 1)
        )

    def test_infinite_capacity_and_weight(self):
        self.assertFalse(
            request_allowed(
                "CARGO", "OPEN", True,
                available_weight=float("inf"),
                cargo_weight=float("inf"),
            )
        )


def load_tests(loader, tests, pattern):
    """Run the original AI tests against the reviewed function."""
    original = test_booking_ai.request_allowed
    test_booking_ai.request_allowed = request_allowed

    class RestoreFunction(unittest.TestSuite):
        def run(self, result, debug=False):
            try:
                return super().run(result, debug)
            finally:
                test_booking_ai.request_allowed = original

    suite = RestoreFunction()
    suite.addTests(
        loader.loadTestsFromModule(test_booking_ai)
    )
    suite.addTests(tests)
    return suite


if __name__ == "__main__":
    unittest.main()