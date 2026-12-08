
import time
import threading


class CircuitBreaker:
    """
    Prevents repeated calls after failures.

    CLOSED: Requests are allowed.
    OPEN: Requests are temporarily blocked.
    HALF_OPEN: One trial request is allowed.
    """

    def __init__(self, failure_threshold=3, recovery_timeout=30):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout

        self.failure_count = 0
        self.state = "CLOSED"
        self.opened_at = None
        self.lock = threading.Lock()

    def allow_request(self):
        with self.lock:
            if self.state == "OPEN":
                elapsed = time.monotonic() - self.opened_at

                if elapsed >= self.recovery_timeout:
                    self.state = "HALF_OPEN"
                    return True

                return False

            if self.state == "HALF_OPEN":
                return False

            return True

    def record_success(self):
        with self.lock:
            self.failure_count = 0
            self.state = "CLOSED"
            self.opened_at = None

    def record_failure(self):
        with self.lock:
            self.failure_count += 1

            if self.failure_count >= self.failure_threshold:
                self.state = "OPEN"
                self.opened_at = time.monotonic()

    def get_state(self):
        with self.lock:
            return self.state
