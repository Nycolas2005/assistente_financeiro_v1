import logging
from contextlib import asynccontextmanager
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware

from app.api.v1.router import router as api_router
from app.core.config import get_settings
from app.core.exceptions import (
    pluggy_exception_handler,
    unexpected_exception_handler,
    validation_exception_handler,
)
from app.core.logging import configure_logging
from app.infrastructure.database.session import dispose_engine
from app.infrastructure.integrations.pluggy.exceptions import PluggyIntegrationError

settings = get_settings()
configure_logging(settings.log_level)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI):
    yield
    await dispose_engine()


def create_application() -> FastAPI:
    docs_url = "/docs" if settings.enable_api_docs else None
    redoc_url = "/redoc" if settings.enable_api_docs else None
    openapi_url = "/openapi.json" if settings.enable_api_docs else None

    application = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=(
            "REST API for a personal finance assistant.\n\n"
            "The API is versioned and reads authorized personal banking data through Pluggy. "
            "Provider credentials remain server-side, and this release does not implement "
            "persistence, synchronization, transfers, webhooks, or artificial intelligence."
        ),
        docs_url=docs_url,
        redoc_url=redoc_url,
        openapi_url=openapi_url,
        contact={"name": "Personal Finance Assistant"},
        license_info={"name": "Private project"},
        openapi_tags=[
            {"name": "Health", "description": "Application and dependency health checks."},
            {"name": "System", "description": "Public API metadata."},
            {
                "name": "Integrations",
                "description": "External provider connectivity and authorized items.",
            },
            {"name": "Accounts", "description": "Authorized bank accounts and credit cards."},
            {"name": "Transactions", "description": "Paginated transaction queries."},
            {"name": "Dashboard", "description": "Read-only dashboard aggregates."},
        ],
        swagger_ui_parameters={
            "deepLinking": True,
            "filter": True,
            "displayRequestDuration": True,
            "docExpansion": "none",
            "syntaxHighlight.activate": True,
        },
        lifespan=lifespan,
    )
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.parsed_cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["*"],
        expose_headers=["X-Request-ID"],
    )
    application.add_middleware(RequestIDMiddleware)
    application.add_exception_handler(RequestValidationError, validation_exception_handler)
    application.add_exception_handler(PluggyIntegrationError, pluggy_exception_handler)
    application.add_exception_handler(Exception, unexpected_exception_handler)
    application.include_router(api_router, prefix=settings.api_v1_prefix)
    return application


class RequestIDMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        request_id = request.headers.get("X-Request-ID", str(uuid4()))
        request.state.request_id = request_id
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        logger.info(
            "request_completed method=%s status=%s",
            request.method,
            response.status_code,
            extra={"request_id": request_id},
        )
        return response


app = create_application()
