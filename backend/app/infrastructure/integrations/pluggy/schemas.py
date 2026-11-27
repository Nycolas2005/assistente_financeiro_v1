from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


def _extract_name(value: object) -> object:
    if isinstance(value, dict):
        return value.get("name")
    return value


class PluggyAuthRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    client_id: str = Field(alias="clientId")
    client_secret: str = Field(alias="clientSecret")


class PluggyAuthResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")

    api_key: str = Field(alias="apiKey")


class PluggyStatusResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: str
    configured: bool
    provider: str = "pluggy"
    detail: str


class PluggyItem(BaseModel):
    model_config = ConfigDict(extra="ignore")

    id: UUID
    status: str | None = None
    connector_name: str | None = Field(default=None, alias="connectorName")
    institution_name: str | None = Field(default=None, alias="institution")
    consent_expires_at: datetime | None = Field(default=None, alias="consentExpiresAt")
    last_updated_at: datetime | None = Field(default=None, alias="updatedAt")

    @field_validator("connector_name", "institution_name", mode="before")
    @classmethod
    def normalize_names(cls, value: object) -> object:
        return _extract_name(value)


class PluggyCreditData(BaseModel):
    model_config = ConfigDict(extra="ignore")

    brand: str | None = None
    available_credit_limit: Decimal | None = Field(default=None, alias="availableCreditLimit")
    credit_limit: Decimal | None = Field(default=None, alias="creditLimit")


class PluggyAccount(BaseModel):
    model_config = ConfigDict(extra="ignore")

    id: UUID
    item_id: UUID = Field(alias="itemId")
    name: str | None = None
    type: str | None = None
    subtype: str | None = None
    balance: Decimal | None = None
    currency_code: str | None = Field(default=None, alias="currencyCode")
    institution_name: str | None = Field(default=None, alias="institution")
    updated_at: datetime | None = Field(default=None, alias="updatedAt")
    credit_data: PluggyCreditData | None = Field(default=None, alias="creditData")

    @field_validator("institution_name", mode="before")
    @classmethod
    def normalize_institution_name(cls, value: object) -> object:
        return _extract_name(value)


class PluggyCreditCard(BaseModel):
    model_config = ConfigDict(extra="ignore")

    id: UUID
    item_id: UUID = Field(alias="itemId")
    name: str | None = None
    brand: str | None = None
    currency_code: str | None = Field(default=None, alias="currencyCode")
    available_limit: Decimal | None = None
    total_limit: Decimal | None = None
    institution_name: str | None = None
    updated_at: datetime | None = None


class PluggyTransaction(BaseModel):
    model_config = ConfigDict(extra="ignore")

    id: UUID
    account_id: UUID = Field(alias="accountId")
    description: str | None = None
    amount: Decimal
    date: datetime
    currency_code: str | None = Field(default=None, alias="currencyCode")
    category: str | None = None
    type: str | None = None
    status: str | None = None
    merchant_name: str | None = Field(default=None, alias="merchantName")


class PluggyPage[T](BaseModel):
    model_config = ConfigDict(extra="ignore")

    results: list[T] = Field(default_factory=list)
    total: int | None = None
    page: int | None = None
    page_size: int | None = Field(default=None, alias="pageSize")
    total_pages: int | None = Field(default=None, alias="totalPages")
