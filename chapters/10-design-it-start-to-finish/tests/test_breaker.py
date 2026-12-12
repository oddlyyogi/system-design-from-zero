import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "app"))
from breaker import Breaker, BreakerOpen


class Clock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


def fail():
    raise ConnectionError("scanner down")


def test_opens_after_max_failures():
    breaker = Breaker(max_failures=3, clock=Clock())
    for _ in range(3):
        with pytest.raises(ConnectionError):
            breaker.call(fail)
    assert breaker.state == "open"
    with pytest.raises(BreakerOpen):
        breaker.call(lambda: "never called")


def test_half_open_then_closed_on_success():
    clock = Clock()
    breaker = Breaker(max_failures=1, reset_after=10, clock=clock)
    with pytest.raises(ConnectionError):
        breaker.call(fail)
    clock.now = 11
    assert breaker.call(lambda: "ok") == "ok"
    assert breaker.state == "closed"


def test_half_open_failure_opens_again():
    clock = Clock()
    breaker = Breaker(max_failures=1, reset_after=10, clock=clock)
    with pytest.raises(ConnectionError):
        breaker.call(fail)
    clock.now = 11
    with pytest.raises(ConnectionError):
        breaker.call(fail)
    assert breaker.state == "open"


def test_half_open_allows_one_trial_call():
    clock = Clock()
    breaker = Breaker(max_failures=1, reset_after=10, clock=clock)
    with pytest.raises(ConnectionError):
        breaker.call(fail)
    clock.now = 11

    def trial():
        with pytest.raises(BreakerOpen):
            breaker.call(lambda: "second caller")
        return "ok"

    assert breaker.call(trial) == "ok"
