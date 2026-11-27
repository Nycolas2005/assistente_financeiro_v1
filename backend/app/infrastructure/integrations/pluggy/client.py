import logging
import re
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import date
from typing import Any, TypeVar
from urllib.parse import parse_qs, urlparse
from uuid import UUID

import httpx
from pydantic import BaseModel, ValidationError

from app.core.config import Settings
from app.infrastructure.integrations.pluggy.auth import PluggyAuthenticator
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
from app.infrastructure.integrations.pluggy.schemas import (
    PluggyAccount,
    PluggyCreditCard,
    PluggyItem,
    PluggyPage,
    PluggyTransaction,
)

ModelT = TypeVar("ModelT", bound=BaseModel)
MAX_PAGE_SIZE = 500
UUID_PATH_PART = re.compile(r"/[0-9a-fA-F-]{36}(?=/|$)")
logger = logging.getLogger(__name__)


class PluggyClient:
    def __init__(self, settings: Settings, client: httpx.AsyncClient) -> None:
        self._client = client
        self._authenticator = PluggyAuthenticator(settings, client)
        self._authorized_item_ids = set(settings.pluggy_item_ids)

    async def check_connectivity(self) -> None:
        await self._authenticator.get_api_key()

    async def get_items(self) -> list[PluggyItem]:
        self._ensure_item_ids_configured()
        return [await self.get_item(item_id) for item_id in self._authorized_item_ids]

    async def get_item(self, item_id: UUID) -> PluggyItem:
        self._ensure_item_allowed(item_id)
        payload = await self._request("GET", f"/items/{item_id}")
        return self._parse_model(PluggyItem, payload)

    async def get_accounts(
        self,
        item_id: UUID | None = None,
        account_type: str | None = None,
    ) -> list[PluggyAccount]:
        self._ensure_item_ids_configured()
        item_ids = self._resolve_item_ids(item_id)
        accounts: list[PluggyAccount] = []
        for authorized_item_id in item_ids:
            accounts.extend(await self._get_accounts_for_item(authorized_item_id, account_type))
        return accounts

    async def get_account(self, account_id: UUID) -> PluggyAccount:
        payload = await self._request("GET", f"/accounts/{account_id}")
        account = self._parse_model(PluggyAccount, payload)
        self._ensure_item_allowed(account.item_id)
        return account

    async def get_credit_cards(self, item_id: UUID | None = None) -> list[PluggyCreditCard]:
        accounts = await self.get_accounts(item_id, account_type="CREDIT")
        return [self.credit_card_from_account(account) for account in accounts]

    async def get_transactions(
        self,
        *,
        account_id: UUID,
        page: int,
        page_size: int,
        from_date: date | None = None,
        to_date: date | None = None,
    ) -> PluggyPage[PluggyTransaction]:
        account = await self.get_account(account_id)
        transactions: list[PluggyTransaction] = []
        next_cursor: str | None = None
        for _ in range(page):
            params: dict[str, Any] = {"accountId": str(account.id)}
            if from_date:
                params["dateFrom"] = from_date.isoformat()
            if to_date:
                params["dateTo"] = to_date.isoformat()
            if next_cursor:
                params["after"] = next_cursor
            payload = await self._request("GET", "/v2/transactions", params=params)
            transactions.extend(
                self._parse_model(PluggyTransaction, item) for item in self._results(payload)
            )
            next_cursor = self._extract_cursor(payload.get("next"))
            if not next_cursor:
                break

        start = (page - 1) * page_size
        selected = transactions[start : start + page_size]
        total_pages = page + 1 if next_cursor else page
        try:
            return PluggyPage[PluggyTransaction](
                results=selected,
                total=None,
                page=page,
                pageSize=page_size,
                totalPages=total_pages,
            )
        except ValidationError as exc:
            raise PluggyContractError("Pluggy returned an invalid transactions payload.") from exc

    async def get_transaction(self, transaction_id: UUID) -> PluggyTransaction:
        payload = await self._request("GET", f"/transactions/{transaction_id}")
        transaction = self._parse_model(PluggyTransaction, payload)
        await self.get_account(transaction.account_id)
        return transaction

    async def _get_accounts_for_item(
        self,
        item_id: UUID,
        account_type: str | None,
    ) -> list[PluggyAccount]:
        payload = await self._request(
            "GET",
            "/accounts",
            params={"itemId": str(item_id)},
        )

        accounts = [self._parse_model(PluggyAccount, item) for item in self._results(payload)]

        for account in accounts:
            self._ensure_item_allowed(account.item_id)

        if account_type:
            return [account for account in accounts if account.type == account_type]

        return accounts

    async def _request(self, method: str, path: str, **kwargs: Any) -> dict[str, Any]:
        operation = self._operation_name(method, path)
        for attempt in range(2):
            started = time.perf_counter()
            response: httpx.Response | None = None
            try:
                api_key = await self._authenticator.get_api_key()
                response = await self._client.request(
                    method,
                    path,
                    headers={"X-API-KEY": api_key},
                    **kwargs,
                )
                if response.status_code == 401 and attempt == 0:
                    self._authenticator.invalidate()
                    continue
                self._raise_for_status(response)
                try:
                    payload = response.json()
                except ValueError as exc:
                    raise PluggyContractError("Pluggy returned an invalid JSON response.") from exc
                if not isinstance(payload, dict):
                    raise PluggyContractError("Pluggy returned an invalid response shape.")
                return payload
            except httpx.TimeoutException as exc:
                self._log_failure(operation, type(exc).__name__, None, started)
                raise PluggyUnavailableError("Pluggy request timed out.") from exc
            except httpx.HTTPError as exc:
                self._log_failure(operation, type(exc).__name__, None, started)
                raise PluggyUnavailableError("Pluggy request failed.") from exc
            except PluggyIntegrationError as exc:
                self._log_failure(
                    operation,
                    type(exc).__name__,
                    response.status_code if response else None,
                    started,
                )
                raise
        raise PluggyAuthenticationError("Pluggy authentication failed.")

    @staticmethod
    def _operation_name(method: str, path: str) -> str:
        safe_path = UUID_PATH_PART.sub("/{id}", path.split("?", 1)[0])
        return f"{method} {safe_path}"

    @staticmethod
    def _log_failure(
        operation: str,
        exception_type: str,
        status_code: int | None,
        started: float,
    ) -> None:
        logger.warning(
            "pluggy_request_failed operation=%s exception_type=%s status_http=%s duration_ms=%d",
            operation,
            exception_type,
            status_code if status_code is not None else "none",
            round((time.perf_counter() - started) * 1000),
        )

    @staticmethod
    def _parse_model(model_type: type[ModelT], payload: Any) -> ModelT:
        try:
            return model_type.model_validate(payload)
        except ValidationError as exc:
            raise PluggyContractError(
                f"Pluggy returned an invalid {model_type.__name__} payload."
            ) from exc

    @staticmethod
    def _results(payload: dict[str, Any]) -> list[dict[str, Any]]:
        results = payload.get("results", [])
        return results if isinstance(results, list) else []

    @staticmethod
    def _extract_cursor(next_link: Any) -> str | None:
        if next_link is None:
            return None
        if not isinstance(next_link, str):
            raise PluggyContractError("Pluggy returned an invalid transaction cursor.")
        cursor = parse_qs(urlparse(next_link).query).get("after")
        if not cursor or not cursor[0]:
            raise PluggyContractError("Pluggy returned an invalid transaction cursor.")
        return cursor[0]

    def _resolve_item_ids(self, item_id: UUID | None) -> list[UUID]:
        if item_id:
            self._ensure_item_allowed(item_id)
            return [item_id]
        return list(self._authorized_item_ids)

    def _ensure_item_ids_configured(self) -> None:
        if not self._authorized_item_ids:
            raise PluggyConfigurationError("Authorized Pluggy item IDs are not configured.")

    def _ensure_item_allowed(self, item_id: UUID) -> None:
        if item_id not in self._authorized_item_ids:
            raise PluggyUnauthorizedResourceError("The requested resource is not authorized.")

    @staticmethod
    def credit_card_from_account(account: PluggyAccount) -> PluggyCreditCard:
        credit_data = account.credit_data
        return PluggyCreditCard(
            id=account.id,
            itemId=account.item_id,
            name=account.name,
            brand=credit_data.brand if credit_data else None,
            currencyCode=account.currency_code,
            available_limit=(credit_data.available_credit_limit if credit_data else None),
            total_limit=credit_data.credit_limit if credit_data else None,
            institution_name=account.institution_name,
            updated_at=account.updated_at,
        )

    @staticmethod
    def _raise_for_status(response: httpx.Response) -> None:
        if response.status_code == 404:
            raise PluggyNotFoundError("Pluggy resource was not found.")
        if response.status_code == 429:
            raise PluggyRateLimitError("Pluggy rate limit reached.")
        if response.status_code in {401, 403}:
            raise PluggyAuthenticationError("Pluggy authentication failed.")
        if 400 <= response.status_code < 500:
            raise PluggyRequestError("Pluggy rejected the request parameters.")
        if response.is_error:
            raise PluggyUnavailableError("Pluggy returned an unexpected response.")


@asynccontextmanager
async def pluggy_client(settings: Settings) -> AsyncIterator[PluggyClient]:
    timeout = httpx.Timeout(20.0, connect=5.0)
    async with httpx.AsyncClient(
        base_url=settings.pluggy_base_url.rstrip("/"), timeout=timeout
    ) as client:
        yield PluggyClient(settings, client)
