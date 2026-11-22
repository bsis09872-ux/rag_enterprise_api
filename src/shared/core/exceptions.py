from typing import Generic, TypeVar
from fastapi import status

# Type variable (타입 변수): placeholder for the type of `errors`, e.g. dict or list
T = TypeVar("T")

class SharedException(Exception, Generic[T]):
    """Base class (공통 부모 클래스) for all app exceptions.
    Raise a subclass anywhere; the exception handler (예외 핸들러) turns it into an APIResponse."""
    def __init__(
            self,
            message : str,
            status_code : int = status.HTTP_400_BAD_REQUEST,
            error_code : str = "BAD_REQUEST",
            errors : T | None = None,
    ):
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        self.errors : T | None = errors
        super().__init__(message)

class BadRequestException(SharedException[T]):
    """400: invalid input from the client. `errors` can hold field-level details."""
    def __init__(self, message: str, error_code: str = "BAD_REQUEST", errors: T | None = None):
        super().__init__(message=message, status_code=status.HTTP_400_BAD_REQUEST, error_code=error_code, errors=errors)

class NotFoundException(SharedException[None]):
    """404: the requested resource (리소스) does not exist. No `errors` payload."""
    def __init__(self, message:str = "리소스를 찾을 수 없습니다.", error_code: str ="NOT_FOUND"):
        super().__init__(message=message, status_code=status.HTTP_404_NOT_FOUND, error_code=error_code, errors=None)
        