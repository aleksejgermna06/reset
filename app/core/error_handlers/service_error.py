from app.core.error_handlers.error_code import ErrorCode


class ServiceError(Exception):
    def __init__(self, code: ErrorCode, message: str = "", status_code: int = 400):
        self.code: ErrorCode = code
        self.message: str = message or code.value
        self.status_code: int = status_code

        super().__init__(self.message)
