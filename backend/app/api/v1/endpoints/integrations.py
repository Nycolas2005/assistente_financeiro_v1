from uuid import UUID

from fastapi import APIRouter

from app.core.config import get_settings
from app.infrastructure.integrations.pluggy.client import pluggy_client
from app.infrastructure.integrations.pluggy.schemas import PluggyItem
from app.schemas.banking import ItemResponse

router = APIRouter(prefix="/integrations/pluggy", tags=["Integrations"])
settings = get_settings()


@router.get(
    "/items",
    response_model=list[ItemResponse],
    operation_id="listPluggyItems",
    responses={503: {"description": "Pluggy is unavailable or not configured."}},
)
async def list_items() -> list[ItemResponse]:
    async with pluggy_client(settings) as client:
        items = await client.get_items()
    return [_to_item_response(item) for item in items]


@router.get(
    "/items/{item_id}",
    response_model=ItemResponse,
    operation_id="getPluggyItem",
    responses={
        403: {"description": "The item is not configured as authorized."},
        404: {"description": "Item not found."},
    },
)
async def get_item(item_id: UUID) -> ItemResponse:
    async with pluggy_client(settings) as client:
        item = await client.get_item(item_id)
    return _to_item_response(item)


def _to_item_response(item: PluggyItem) -> ItemResponse:
    return ItemResponse(
        id=item.id,
        status=item.status,
        connector_name=item.connector_name,
        institution_name=item.institution_name,
        consent_expires_at=item.consent_expires_at,
        last_updated_at=item.last_updated_at,
    )
