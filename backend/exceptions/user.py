from backend.exceptions.base import ConflictError


class UserAlreadyExistsError(ConflictError):
    pass
