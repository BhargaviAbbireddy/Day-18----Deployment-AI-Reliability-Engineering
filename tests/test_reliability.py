
import unittest
from unittest.mock import patch

from src.reliability import CircuitBreaker


class TestCircuitBreaker(unittest.TestCase):

    def test_initial_state_is_closed(self):
        breaker = CircuitBreaker()

        self.assertEqual(breaker.get_state(), "CLOSED")
        self.assertTrue(breaker.allow_request())

    def test_opens_after_three_failures(self):
        breaker = CircuitBreaker(
            failure_threshold=3,
            recovery_timeout=30
        )

        breaker.record_failure()
        breaker.record_failure()
        breaker.record_failure()

        self.assertEqual(breaker.get_state(), "OPEN")
        self.assertFalse(breaker.allow_request())

    def test_success_resets_breaker(self):
        breaker = CircuitBreaker()

        breaker.record_failure()
        breaker.record_success()

        self.assertEqual(breaker.get_state(), "CLOSED")
        self.assertTrue(breaker.allow_request())

    def test_half_open_after_recovery_timeout(self):
        breaker = CircuitBreaker(
            failure_threshold=3,
            recovery_timeout=30
        )

        breaker.record_failure()
        breaker.record_failure()
        breaker.record_failure()

        with patch("src.reliability.time.monotonic", return_value=100):
            breaker.opened_at = 0

            self.assertTrue(breaker.allow_request())
            self.assertEqual(breaker.get_state(), "HALF_OPEN")

    def test_success_closes_half_open_breaker(self):
        breaker = CircuitBreaker(
            failure_threshold=3,
            recovery_timeout=30
        )

        breaker.record_failure()
        breaker.record_failure()
        breaker.record_failure()

        with patch("src.reliability.time.monotonic", return_value=100):
            breaker.opened_at = 0
            breaker.allow_request()

        breaker.record_success()

        self.assertEqual(breaker.get_state(), "CLOSED")
        self.assertTrue(breaker.allow_request())


if __name__ == "__main__":
    unittest.main()
