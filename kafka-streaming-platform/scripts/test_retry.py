import logging

from src.reliability.retry import retry
from src.reliability.exceptions import (
    RetryableError,
    TransientStorageError,
    TransientNetworkError,
)

logging.basicConfig(level=logging.INFO)

attempt_count = 0


def unstable_storage_operation() -> str:
    global attempt_count
    attempt_count += 1

    print(f"Executing attempt {attempt_count}")

    if attempt_count == 1:
        raise TransientStorageError("Storage temporarily unavailable")

    if attempt_count == 2:
        raise TransientNetworkError("Network connection interrupted")

    return "Storage operation completed"


result = retry(
    operation=unstable_storage_operation,
    retryable_exceptions=(RetryableError,),
    max_attempts=3,
    base_delay=1,
    max_delay=5,
)

print(f"Final result: {result}")
