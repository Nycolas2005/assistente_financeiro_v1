from collections.abc import Mapping
from typing import Any

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.infrastructure.integrations.pluggy.exceptions import (
    PluggyAuthenticationError,
    PluggyConfigurationError,
    PluggyContractError,
    PluggyIntegrationError,
    PluggyNotFoundError,
    PluggyRateLimitError,
    PluggyRequestError,
    PluggyUnauthorizedResourceError,
    PluggyUnavailableError,
)


async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    return problem_response(
        status_code=422,
        title="Request validation failed",
        detail="One or more request fields are invalid.",
        request=request,
        errors=exc.errors(),
    )


async def pluggy_exception_handler(request: Request, exc: PluggyIntegrationError) -> JSONResponse:
    status_code, title, detail = _pluggy_error_details(exc)
    return problem_response(
        status_code=status_code,
        title=title,
        detail=detail,
        request=request,
    )


async def unexpected_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    return problem_response(
        status_code=500,
        title="Internal server error",
        detail="The server could not complete the request.",
        request=request,
    )


def _pluggy_error_details(exc: PluggyIntegrationError) -> tuple[int, str, str]:
    if isinstance(exc, PluggyConfigurationError):
        return 503, "Integration not configured", "The Pluggy integration is not configured."
    if isinstance(exc, PluggyAuthenticationError):
        return 502, "Provider authentication failed", "Pluggy authentication failed."
    if isinstance(exc, PluggyContractError):
        return 502, "Provider contract error", "Pluggy returned an unsupported response format."
    if isinstance(exc, PluggyRequestError):
        return 502, "Provider request rejected", "Pluggy rejected the request parameters."
    if isinstance(exc, PluggyUnauthorizedResourceError):
        return 403, "Unauthorized resource", "The requested resource is not authorized."
    if isinstance(exc, PluggyNotFoundError):
        return 404, "Resource not found", "The requested provider resource was not found."
    if isinstance(exc, PluggyRateLimitError):
        return 429, "Provider rate limit", "The Pluggy rate limit was reached."
    if isinstance(exc, PluggyUnavailableError):
        return 503, "Provider unavailable", "Pluggy is temporarily unavailable."
    return 502, "Provider error", "The Pluggy request could not be completed."


def problem_response(
    *,
    status_code: int,
    title: str,
    detail: str,
    request: Request,
    errors: list[Mapping[str, Any]] | None = None,
) -> JSONResponse:
    body: dict[str, Any] = {
        "type": "about:blank",
        "title": title,
        "status": status_code,
        "detail": detail,
        "instance": str(request.url.path),
        "request_id": getattr(request.state, "request_id", None),
    }
    if errors is not None:
        body["errors"] = errors
    return JSONResponse(
        status_code=status_code,
        content=body,
        media_type="application/problem+json",
    )
