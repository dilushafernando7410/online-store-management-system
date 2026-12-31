"""Business errors raised by the service layer.

Services do not know about HTTP. app/main.py converts these to status codes.
"""


class NotFoundError(Exception):
    """The requested record does not exist (HTTP 404)."""


class ConflictError(Exception):
    """The request is valid but breaks a business rule (HTTP 409)."""
