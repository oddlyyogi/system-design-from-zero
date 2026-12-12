import random
import time


def backoff(attempt, base=0.1, cap=2.0):
    return random.uniform(0, min(cap, base * 2**attempt))  # full jitter


def retry(fn, attempts=3, errors=(Exception,), sleep=time.sleep):
    for attempt in range(attempts):
        try:
            return fn()
        except errors:
            if attempt == attempts - 1:
                raise
            sleep(backoff(attempt))
