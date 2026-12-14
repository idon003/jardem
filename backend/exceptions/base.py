class DomainError(Exception):
    """Business rule violation. Turned into an HTTP response in backend.main."""

    status_code = 400


class ForbiddenError(DomainError):
    status_code = 403


class NotFoundError(DomainError):
    status_code = 404


class ConflictError(DomainError):
    status_code = 409
