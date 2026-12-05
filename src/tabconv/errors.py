"""Domain-specific exceptions for tabconv."""


class ConversionError(ValueError):
    """Raised when input data cannot be converted safely."""
