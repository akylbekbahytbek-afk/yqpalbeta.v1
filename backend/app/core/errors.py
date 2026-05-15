from __future__ import annotations

from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.core.logging import logger


def _error_code_for_status(status_code: int) -> str:
    mapping = {
        400: "bad_request",
        401: "unauthorized",
        403: "forbidden",
        404: "not_found",
        409: "conflict",
        422: "unprocessable_entity",
        429: "rate_limited",
        500: "internal_error",
        502: "bad_gateway",
    }
    return mapping.get(status_code, f"http_{status_code}")


def _request_id_from(request: Request) -> str:
    request_id = getattr(request.state, "request_id", None)
    if request_id:
        return str(request_id)
    generated = str(uuid4())
    request.state.request_id = generated
    return generated


def _http_exception_content(exc: HTTPException, request_id: str) -> dict:
    if isinstance(exc.detail, dict):
        content = dict(exc.detail)
        content.setdefault("detail", "Request failed")
        content.setdefault("error_code", _error_code_for_status(exc.status_code))
    else:
        content = {
            "detail": exc.detail,
            "error_code": _error_code_for_status(exc.status_code),
        }
    content["request_id"] = request_id
    return content


def install_error_handling(app: FastAPI) -> None:
    @app.middleware("http")
    async def request_id_middleware(request: Request, call_next):
        request_id = _request_id_from(request)
        logger.info("request_start request_id=%s method=%s path=%s", request_id, request.method, request.url.path)
        try:
            response = await call_next(request)
        except Exception as e:
            logger.exception(
                "request_error request_id=%s error_type=%s",
                request_id,
                type(e).__name__,
            )
            response = JSONResponse(
                status_code=500,
                content={
                    "detail": "Internal server error",
                    "error_code": "internal_error",
                    "request_id": request_id,
                },
            )
        
        response.headers["X-Request-ID"] = request_id
        logger.info(
            "request_end request_id=%s method=%s path=%s status=%s",
            request_id,
            request.method,
            request.url.path,
            response.status_code,
        )
        return response

    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        request_id = _request_id_from(request)
        response = JSONResponse(
            status_code=exc.status_code,
            content=_http_exception_content(exc, request_id),
        )
        response.headers["X-Request-ID"] = request_id
        return response

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        request_id = _request_id_from(request)
        response = JSONResponse(
            status_code=422,
            content={
                "detail": "Validation error",
                "errors": exc.errors(),
                "error_code": "validation_error",
                "request_id": request_id,
            },
        )
        response.headers["X-Request-ID"] = request_id
        return response

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        request_id = _request_id_from(request)
        logger.exception(
            "unhandled_exception request_id=%s error_type=%s",
            request_id,
            type(exc).__name__,
        )
        response = JSONResponse(
            status_code=500,
            content={
                "detail": "Internal server error",
                "error_code": "internal_error",
                "request_id": request_id,
            },
        )
        response.headers["X-Request-ID"] = request_id
        return response
