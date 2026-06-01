class CasabusError(Exception):
    """Base package exception."""


class APIRequestError(CasabusError):
    """Raised when the remote API request fails."""


class DataParsingError(CasabusError):
    """Raised when API payloads cannot be parsed into the expected schema."""
