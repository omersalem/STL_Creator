from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from loguru import logger


class AppError(Exception):
    """Base application exception for managed failure states."""

    def __init__(self, message: str, status_code: int = 400) -> None:
        self.message = message
        self.status_code = status_code
        super().__init__(message)


def register_exception_handlers(app: FastAPI) -> None:
    """Binds exception handlers to the FastAPI app instance."""

    @app.exception_handler(AppError)
    async def app_exception_handler(request: Request, exc: AppError) -> JSONResponse:
        logger.error(f"Managed exception raised: {exc.message} on path {request.url.path}")
        return JSONResponse(
            status_code=exc.status_code, content={"success": False, "error": exc.message}
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        errors = exc.errors()
        # Format errors into a readable string
        error_details = "; ".join(
            [f"{'.'.join(str(loc_val) for loc_val in err['loc'])}: {err['msg']}" for err in errors]
        )
        logger.warning(f"Request validation failed on {request.url.path}: {error_details}")
        return JSONResponse(
            status_code=422,
            content={
                "success": False,
                "error": f"Validation error: {error_details}",
                "details": errors,
            },
        )

    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, _exc: Exception) -> JSONResponse:
        logger.exception(f"Unhandled exception encountered on path {request.url.path}")
        return JSONResponse(
            status_code=500,
            content={"success": False, "error": "Internal server error. Please check server logs."},
        )
