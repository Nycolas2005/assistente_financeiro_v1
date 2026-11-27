from fastapi import APIRouter

from app.core.config import get_settings
from app.infrastructure.integrations.pluggy.client import pluggy_client
from app.infrastructure.integrations.pluggy.schemas import PluggyAccount, PluggyCreditCard
from app.schemas.banking import AccountResponse, CreditCardResponse, DashboardSummaryResponse

router = APIRouter(tags=["Dashboard"])
settings = get_settings()


@router.get(
    "/dashboard/summary",
    response_model=DashboardSummaryResponse,
    operation_id="getDashboardSummary",
    responses={503: {"description": "Pluggy is unavailable or not configured."}},
)
async def dashboard_summary() -> DashboardSummaryResponse:
    async with pluggy_client(settings) as client:
        all_accounts = await client.get_accounts()
    accounts = [account for account in all_accounts if account.type == "BANK"]
    cards = [
        client.credit_card_from_account(account)
        for account in all_accounts
        if account.type == "CREDIT"
    ]
    timestamps = [item.updated_at for item in [*accounts, *cards] if item.updated_at]
    return DashboardSummaryResponse(
        accounts=[_to_account_response(account) for account in accounts],
        credit_cards=[_to_credit_card_response(card) for card in cards],
        updated_at=max(timestamps) if timestamps else None,
    )


def _to_account_response(account: PluggyAccount) -> AccountResponse:
    return AccountResponse(
        id=account.id,
        item_id=account.item_id,
        name=account.name,
        type=account.type,
        subtype=account.subtype,
        balance=account.balance,
        currency_code=account.currency_code,
        institution_name=account.institution_name,
        updated_at=account.updated_at,
    )


def _to_credit_card_response(card: PluggyCreditCard) -> CreditCardResponse:
    return CreditCardResponse(
        id=card.id,
        item_id=card.item_id,
        name=card.name,
        brand=card.brand,
        currency_code=card.currency_code,
        available_limit=card.available_limit,
        total_limit=card.total_limit,
        institution_name=card.institution_name,
        updated_at=card.updated_at,
    )
