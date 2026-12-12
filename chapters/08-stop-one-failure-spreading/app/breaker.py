import time


class BreakerOpen(Exception):
    pass


class Breaker:
    def __init__(self, max_failures=5, reset_after=10.0, clock=None):
        self.max_failures = max_failures
        self.reset_after = reset_after
        self.clock = clock or time.monotonic
        self.state = "closed"
        self.failures = 0
        self.opened_at = 0.0

    def call(self, fn):
        if self.state == "open":
            if self.clock() - self.opened_at < self.reset_after:
                raise BreakerOpen("circuit is open")
            self.state = "half-open"
        elif self.state == "half-open":
            raise BreakerOpen("a trial call is already running")
        try:
            result = fn()
        except Exception:
            self.record_failure()
            raise
        self.state, self.failures = "closed", 0
        return result

    def record_failure(self):
        self.failures += 1
        if self.state == "half-open" or self.failures >= self.max_failures:
            self.state = "open"
            self.opened_at = self.clock()
