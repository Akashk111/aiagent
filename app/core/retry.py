"""Retry decorator with exponential backoff for external API integrations."""

from __future__ import annotations

import asyncio
import inspect
import logging
import random
import time
from functools import wraps
from typing import Any, Callable, TypeVar

logger = logging.getLogger(__name__)

F = TypeVar("F", bound=Callable[..., Any])


class ExternalAPIError(Exception):
    """Raised when an upstream external API call fails."""

    def __init__(
        self,
        service: str,
        detail: str,
        *,
        status_code: int | None = None,
        retryable: bool = True,
    ) -> None:
        self.service = service
        self.detail = detail
        self.status_code = status_code
        self.retryable = retryable
        super().__init__(f"[{service}] {detail}")


def _is_retryable(exc: Exception) -> bool:
    if isinstance(exc, ExternalAPIError):
        return exc.retryable
    return isinstance(exc, (TimeoutError, ConnectionError, OSError))


def _compute_delay(
    attempt: int,
    base_delay: float,
    backoff_factor: float,
    max_delay: float,
    jitter: bool,
) -> float:
    delay = min(max_delay, base_delay * (backoff_factor**attempt))
    if jitter:
        delay += random.uniform(0.0, delay * 0.1)
    return delay


def retry_external_api(
    service_name: str,
    *,
    max_retries: int = 3,
    base_delay: float = 0.5,
    backoff_factor: float = 2.0,
    max_delay: float = 10.0,
    jitter: bool = True,
) -> Callable[[F], F]:
    """Retry transient external API failures with exponential backoff.

    Supports both synchronous and asynchronous functions. Performs 1 initial
    attempt plus up to `max_retries` (default 3) retries.
    """

    def decorator(func: F) -> F:
        if inspect.iscoroutinefunction(func):

            @wraps(func)
            async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
                for attempt in range(max_retries + 1):
                    try:
                        return await func(*args, **kwargs)
                    except Exception as exc:
                        if attempt >= max_retries or not _is_retryable(exc):
                            raise
                        delay = _compute_delay(
                            attempt, base_delay, backoff_factor, max_delay, jitter
                        )
                        logger.warning(
                            "External API call to '%s' failed (attempt %d/%d): %s. Retrying in %.2fs.",
                            service_name,
                            attempt + 1,
                            max_retries + 1,
                            exc,
                            delay,
                        )
                        await asyncio.sleep(delay)

            return async_wrapper  # type: ignore[return-value]

        @wraps(func)
        def sync_wrapper(*args: Any, **kwargs: Any) -> Any:
            for attempt in range(max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as exc:
                    if attempt >= max_retries or not _is_retryable(exc):
                        raise
                    delay = _compute_delay(
                        attempt, base_delay, backoff_factor, max_delay, jitter
                    )
                    logger.warning(
                        "External API call to '%s' failed (attempt %d/%d): %s. Retrying in %.2fs.",
                        service_name,
                        attempt + 1,
                        max_retries + 1,
                        exc,
                        delay,
                    )
                    time.sleep(delay)

        return sync_wrapper  # type: ignore[return-value]

    return decorator

