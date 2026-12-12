import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "app"))
from retry import backoff, retry


def test_backoff_stays_under_the_cap():
    for attempt in range(10):
        assert 0 <= backoff(attempt, base=0.1, cap=2.0) <= 2.0


def test_backoff_grows_up_to_the_cap():
    assert max(backoff(0) for _ in range(1000)) <= 0.1
    assert max(backoff(3) for _ in range(1000)) > 0.5


def test_retry_until_success():
    calls = []

    def flaky():
        calls.append(1)
        if len(calls) < 3:
            raise ValueError("not yet")
        return "ok"

    assert retry(flaky, attempts=3, sleep=lambda s: None) == "ok"
    assert len(calls) == 3


def test_retry_gives_up():
    def broken():
        raise ValueError("always")

    with pytest.raises(ValueError):
        retry(broken, attempts=3, sleep=lambda s: None)
