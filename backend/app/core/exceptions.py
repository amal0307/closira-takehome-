class ClosiraError(Exception):
    """Base exception for the Closira API."""


class NotFoundError(ClosiraError):
    """Raised when a requested resource does not exist."""


class ValidationError(ClosiraError):
    """Raised when business-rule validation fails (distinct from Pydantic schema validation)."""