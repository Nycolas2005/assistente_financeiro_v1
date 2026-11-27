from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ItemResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: UUID
    status: str | None
    connector_name: str | None
    institution_name: str | None
    consent_expires_at: datetime | None
    last_updated_at: datetime | None


class AccountResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: UUID
    item_id: UUID
    name: str | None
    type: str | None
    subtype: str | None
    balance: Decimal | None
    currency_code: str | None
    institution_name: str | None
    updated_at: datetime | None


class AccountBalanceResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    account_id: UUID
    balance: Decimal | None
    currency_code: str | None
    updated_at: datetime | None


class CreditCardResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: UUID
    item_id: UUID
    name: str | None
    brand: str | None
    currency_code: str | None
    available_limit: Decimal | None
    total_limit: Decimal | None
    institution_name: str | None
    updated_at: datetime | None


class TransactionResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: UUID
    account_id: UUID
    description: str | None
    amount: Decimal
    date: datetime
    currency_code: str | None
    category: str | None
    type: str | None
    status: str | None
    merchant_name: str | None


class PageResponse[T](BaseModel):
    model_config = ConfigDict(extra="forbid")

    results: list[T]
    total: int | None
    page: int
    page_size: int
    total_pages: int | None


class DashboardSummaryResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    accounts: list[AccountResponse]
    credit_cards: list[CreditCardResponse]
    updated_at: datetime | None = Field(
        description="Latest update timestamp available in the source data."
    )
