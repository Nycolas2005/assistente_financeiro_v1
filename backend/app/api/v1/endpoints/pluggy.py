from fastapi import APIRouter, Response, status

from app.core.config import get_settings
from app.infrastructure.integrations.pluggy.client import pluggy_client
from app.infrastructure.integrations.pluggy.exceptions import (
    PluggyAuthenticationError,
    PluggyUnavailableError,
)
from app.infrastructure.integrations.pluggy.schemas import PluggyStatusResponse

router = APIRouter(prefix="/integrations/pluggy", tags=["Integrations"])
settings = get_settings()


@router.get(
    "/status",
    response_model=PluggyStatusResponse,
    operation_id="getPluggyStatus",
    responses={
        503: {"description": "Pluggy is configured but unavailable."},
    },
)
async def pluggy_status(response: Response) -> PluggyStatusResponse:
    if not settings.pluggy_credentials_configured:
        return PluggyStatusResponse(
            status="not_configured",
            configured=False,
            detail="Pluggy credentials are not configured.",
        )

    try:
        async with pluggy_client(settings) as client:
            await client.check_connectivity()
    except PluggyAuthenticationError:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return PluggyStatusResponse(
            status="authentication_failed",
            configured=True,
            detail="Pluggy credentials were rejected.",
        )
    except PluggyUnavailableError:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return PluggyStatusResponse(
            status="unavailable",
            configured=True,
            detail="Pluggy could not be reached.",
        )

    return PluggyStatusResponse(
        status="connected",
        configured=True,
        detail="Pluggy authentication and connectivity are available.",
    )
