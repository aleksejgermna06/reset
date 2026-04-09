from pydantic import ValidationError

from app.core.error_handlers.service_error import ServiceError
from app.core.error_handlers.error_code import ErrorCode
from app.core.validation import format_validation_error


def register_error_handlers(api) -> None:

    @api.errorhandler(ServiceError)
    def _handle_service_error(e: ServiceError):
        return {
            "error": e.code.value,
            "message": e.message,
        }, e.status_code

    @api.errorhandler(PermissionError)
    def _handle_permission_error(e: PermissionError):
        code = ErrorCode(str(e)) if str(e) else ErrorCode.ACCESS_DENIED

        status_map = {
            ErrorCode.ACCESS_DENIED: 403,
            ErrorCode.EXPERT_ONLY: 403,
        }

        return {"error": code.value}, status_map.get(code, 403)

    @api.errorhandler(LookupError)
    def _handle_lookup_error(e: LookupError):
        code = ErrorCode(str(e)) if str(e) else ErrorCode.NOT_FOUND
        return {"error": code.value}, 404

    @api.errorhandler(ValidationError)
    def _handle_pydantic_validation_error(e: ValidationError):
        return {"error": format_validation_error(e)}, 400

