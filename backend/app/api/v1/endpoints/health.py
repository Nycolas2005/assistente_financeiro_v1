from fastapi import APIRouter, Response, status

from app.core.config import get_settings
from app.infrastructure.database.session import check_database_connection
from app.schemas.health import HealthResponse, InfoResponse, ReadinessResponse

router = APIRouter()
settings = get_settings()


@router.get("/health", response_model=HealthResponse, operation_id="getHealth", tags=["Health"])
async def health() -> HealthResponse:
    return HealthResponse(status="ok", service=settings.app_name, version=settings.app_version)


@router.get(
    "/health/ready",
    response_model=ReadinessResponse,
    operation_id="getReadiness",
    responses={503: {"description": "An essential dependency is unavailable."}},
    tags=["Health"],
)
async def readiness(response: Response) -> ReadinessResponse:
    database_available = await check_database_connection()
    if not database_available:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return ReadinessResponse(
            status="not_ready",
            service=settings.app_name,
            dependencies={"postgresql": "unavailable"},
        )
    return ReadinessResponse(
        status="ready",
        service=settings.app_name,
        dependencies={"postgresql": "available"},
    )


@router.get("/info", response_model=InfoResponse, operation_id="getApiInfo", tags=["System"])
async def info() -> InfoResponse:
    return InfoResponse(
        name=settings.app_name,
        version=settings.app_version,
        environment=settings.environment,
        api_prefix=settings.api_v1_prefix,
    )
