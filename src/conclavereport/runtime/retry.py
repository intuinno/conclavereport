from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import TypeVar

T = TypeVar("T")


@dataclass(frozen=True)
class RetryPolicy:
    attempts: int = 3
    base_delay_seconds: float = 0.25


def with_retries(action: Callable[[], T], policy: RetryPolicy) -> T:
    last_error: Exception | None = None
    for attempt in range(1, policy.attempts + 1):
        try:
            return action()
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            if attempt == policy.attempts:
                break
            time.sleep(policy.base_delay_seconds * attempt)
    assert last_error is not None
    raise last_error
