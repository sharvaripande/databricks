class RetryableError(Exception):
    """Base exception for failures that may succeed on retry."""


class TransientStorageError(RetryableError):
    """Temporary storage or database failure."""


class TransientNetworkError(RetryableError):
    """Temporary network or service communication failure."""
