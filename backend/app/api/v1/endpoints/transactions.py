from datetime import date
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query

from app.core.config import get_settings
from app.infrastructure.integrations.pluggy.client import pluggy_client
from app.infrastructure.integrations.pluggy.schemas import PluggyTransaction
from app.schemas.banking import PageResponse, TransactionResponse

router = APIRouter(tags=["Transactions"])
settings = get_settings()


@router.get(
    "/transactions",
    response_model=PageResponse[TransactionResponse],
    operation_id="listTransactions",
    responses={
        403: {"description": "The account is not attached to an authorized item."},
        503: {"description": "Pluggy is unavailable or not configured."},
    },
)
async def list_transactions(
    account_id: UUID,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=500)] = 50,
    from_date: Annotated[date | None, Query(alias="from")] = None,
    to_date: Annotated[date | None, Query(alias="to")] = None,
    institution: str | None = None,
) -> PageResponse[TransactionResponse]:
    async with pluggy_client(settings) as client:
        account = await client.get_account(account_id)
        if institution and account.institution_name != institution:
            return PageResponse(results=[], total=0, page=page, page_size=page_size, total_pages=0)
        transactions = await client.get_transactions(
            account_id=account_id,
            page=page,
            page_size=page_size,
            from_date=from_date,
            to_date=to_date,
        )
    return PageResponse[TransactionResponse](
        results=[_to_transaction_response(item) for item in transactions.results],
        total=transactions.total,
        page=transactions.page or page,
        page_size=transactions.page_size or page_size,
        total_pages=transactions.total_pages,
    )


@router.get(
    "/transactions/{transaction_id}",
    response_model=TransactionResponse,
    operation_id="getTransaction",
    responses={
        403: {"description": "The transaction is not attached to an authorized item."},
        404: {"description": "Transaction not found."},
    },
)
async def get_transaction(transaction_id: UUID) -> TransactionResponse:
    async with pluggy_client(settings) as client:
        transaction = await client.get_transaction(transaction_id)
    return _to_transaction_response(transaction)


def _to_transaction_response(transaction: PluggyTransaction) -> TransactionResponse:
    return TransactionResponse(
        id=transaction.id,
        account_id=transaction.account_id,
        description=transaction.description,
        amount=transaction.amount,
        date=transaction.date,
        currency_code=transaction.currency_code,
        category=transaction.category,
        type=transaction.type,
        status=transaction.status,
        merchant_name=transaction.merchant_name,
    )
