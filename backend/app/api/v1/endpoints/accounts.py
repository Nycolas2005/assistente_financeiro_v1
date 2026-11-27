from uuid import UUID

from fastapi import APIRouter

from app.core.config import get_settings
from app.infrastructure.integrations.pluggy.client import pluggy_client
from app.infrastructure.integrations.pluggy.schemas import PluggyAccount, PluggyCreditCard
from app.schemas.banking import AccountBalanceResponse, AccountResponse, CreditCardResponse

router = APIRouter(tags=["Accounts"])
settings = get_settings()


@router.get(
    "/accounts",
    response_model=list[AccountResponse],
    operation_id="listAccounts",
    responses={503: {"description": "Pluggy is unavailable or not configured."}},
)
async def list_accounts(item_id: UUID | None = None) -> list[AccountResponse]:
    async with pluggy_client(settings) as client:
        accounts = await client.get_accounts(item_id, account_type="BANK")
    return [_to_account_response(account) for account in accounts]


@router.get(
    "/accounts/credit-cards",
    response_model=list[CreditCardResponse],
    operation_id="listCreditCards",
    responses={503: {"description": "Pluggy is unavailable or not configured."}},
)
async def list_credit_cards(item_id: UUID | None = None) -> list[CreditCardResponse]:
    async with pluggy_client(settings) as client:
        cards = await client.get_credit_cards(item_id)
    return [_to_credit_card_response(card) for card in cards]


@router.get(
    "/accounts/{account_id}",
    response_model=AccountResponse,
    operation_id="getAccount",
    responses={
        403: {"description": "The account is not attached to an authorized item."},
        404: {"description": "Account not found."},
    },
)
async def get_account(account_id: UUID) -> AccountResponse:
    async with pluggy_client(settings) as client:
        account = await client.get_account(account_id)
    return _to_account_response(account)


@router.get(
    "/accounts/{account_id}/balance",
    response_model=AccountBalanceResponse,
    operation_id="getAccountBalance",
    responses={
        403: {"description": "The account is not attached to an authorized item."},
        404: {"description": "Account not found."},
    },
)
async def get_account_balance(account_id: UUID) -> AccountBalanceResponse:
    async with pluggy_client(settings) as client:
        account = await client.get_account(account_id)
    return AccountBalanceResponse(
        account_id=account.id,
        balance=account.balance,
        currency_code=account.currency_code,
        updated_at=account.updated_at,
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
