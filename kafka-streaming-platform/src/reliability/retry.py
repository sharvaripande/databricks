import logging
import random
import time
from collections.abc import Callable
from typing import TypeVar

logger = logging.getLogger(__name__)

T = TypeVar("T")


def retry(
    operation: Callable[[], T],
    retryable_exceptions: tuple[type[Exception], ...],
    max_attempts: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 10.0,
) -> T:
    """
    Retry an operation for explicitly classified transient failures.
    Uses exponential backoff with jitter.
    """

    for attempt in range(1, max_attempts + 1):
        try:
            return operation()

        except retryable_exceptions:
            if attempt == max_attempts:
                logger.exception(
                    "Operation failed after %s attempts",
                    max_attempts,
                )
                raise

            delay = min(
                base_delay * (2 ** (attempt - 1)),
                max_delay,
            )

            jitter = random.uniform(0, delay * 0.2)
            wait_time = delay + jitter

            logger.warning(
                "Transient failure. Attempt %s/%s. "
                "Retrying in %.2f seconds.",
                attempt,
                max_attempts,
                wait_time,
                exc_info=True,
            )

            time.sleep(wait_time)

    raise RuntimeError("Unexpected retry execution path")
