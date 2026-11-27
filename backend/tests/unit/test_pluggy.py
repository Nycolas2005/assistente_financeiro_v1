from decimal import Decimal
from uuid import UUID

import httpx
import pytest
from fastapi import status

from app.api.v1.endpoints.accounts import _to_account_response
from app.core.config import Settings
from app.infrastructure.integrations.pluggy.auth import PluggyAuthenticator
from app.infrastructure.integrations.pluggy.client import PluggyClient
from app.infrastructure.integrations.pluggy.exceptions import (
    PluggyConfigurationError,
    PluggyUnauthorizedResourceError,
)
from app.infrastructure.integrations.pluggy.schemas import PluggyAccount

ITEM_ID = UUID("00000000-0000-0000-0000-000000000001")
ACCOUNT_ID = UUID("00000000-0000-0000-0000-000000000002")


async def test_settings_parse_item_ids_without_exposing_secrets() -> None:
    settings = Settings(
        pluggy_client_id="client",
        pluggy_client_secret="sensitive-value",
        pluggy_item_ids=f"[{ITEM_ID}, {ACCOUNT_ID}]",
    )

    assert settings.pluggy_item_ids == [ITEM_ID, ACCOUNT_ID]
    assert "sensitive-value" not in repr(settings)


async def test_account_mapping_excludes_external_credit_data() -> None:
    account = PluggyAccount.model_validate(
        {
            "id": str(ACCOUNT_ID),
            "itemId": str(ITEM_ID),
            "name": "Checking",
            "type": "BANK",
            "subtype": "CHECKING_ACCOUNT",
            "balance": "12.34",
            "currencyCode": "BRL",
            "creditData": {
                "brand": "Private test brand",
                "availableCreditLimit": "100.00",
                "creditLimit": "200.00",
            },
        }
    )

    response = _to_account_response(account)

    assert response.balance == Decimal("12.34")
    assert "credit_data" not in response.model_dump()


async def test_credit_card_mapping_preserves_currency_alias() -> None:
    account = PluggyAccount.model_validate(
        {
            "id": str(ACCOUNT_ID),
            "itemId": str(ITEM_ID),
            "name": "Credit card",
            "type": "CREDIT",
            "subtype": "CREDIT_CARD",
            "balance": "12.34",
            "currencyCode": "BRL",
            "creditData": {"brand": "Visa", "creditLimit": "1000.00"},
        }
    )

    card = PluggyClient.credit_card_from_account(account)

    assert card.currency_code == "BRL"
    assert card.model_dump(by_alias=True)["currencyCode"] == "BRL"


async def test_transaction_cursor_extracts_after_from_next_link() -> None:
    calls: list[httpx.QueryParams] = []

    async def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == f"/accounts/{ACCOUNT_ID}":
            return httpx.Response(200, json={"id": str(ACCOUNT_ID), "itemId": str(ITEM_ID)})
        if request.url.path == "/auth":
            return httpx.Response(200, json={"apiKey": "synthetic-test-key"})
        if request.url.path == "/v2/transactions":
            calls.append(request.url.params)
            if len(calls) == 1:
                return httpx.Response(
                    200,
                    json={
                        "results": [],
                        "next": f"?accountId={ACCOUNT_ID}&after=cursor-value",
                    },
                )
            assert request.url.params["after"] == "cursor-value"
            return httpx.Response(200, json={"results": [], "next": None})
        return httpx.Response(404)

    settings = Settings(
        pluggy_client_id="client",
        pluggy_client_secret="sensitive-value",
        pluggy_item_ids=[ITEM_ID],
    )
    async with httpx.AsyncClient(
        base_url="https://api.pluggy.ai", transport=httpx.MockTransport(handler)
    ) as client:
        await PluggyClient(settings, client).get_transactions(
            account_id=ACCOUNT_ID,
            page=2,
            page_size=10,
        )

    assert len(calls) == 2
    assert "accountId=" not in calls[1]["after"]


async def test_authenticator_caches_temporary_api_key() -> None:
    calls = 0

    async def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        assert request.url.path == "/auth"
        assert request.headers["content-type"] == "application/json"
        return httpx.Response(status.HTTP_200_OK, json={"apiKey": "synthetic-test-key"})

    settings = Settings(pluggy_client_id="client", pluggy_client_secret="secret")
    async with httpx.AsyncClient(
        base_url="https://api.pluggy.ai", transport=httpx.MockTransport(handler)
    ) as client:
        authenticator = PluggyAuthenticator(settings, client)
        assert await authenticator.get_api_key() == "synthetic-test-key"
        assert await authenticator.get_api_key() == "synthetic-test-key"

    assert calls == 1


async def test_pluggy_client_requires_credentials() -> None:
    settings = Settings()
    async with httpx.AsyncClient(
        transport=httpx.MockTransport(lambda _: httpx.Response(200))
    ) as client:
        pluggy = PluggyClient(settings, client)
        with pytest.raises(PluggyConfigurationError):
            await pluggy.check_connectivity()


async def test_pluggy_client_lists_accounts_and_pages_transactions() -> None:
    async def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/auth":
            return httpx.Response(200, json={"apiKey": "synthetic-test-key"})
        if request.url.path == "/accounts":
            assert request.url.params["itemId"] == str(ITEM_ID)
            assert "page" not in request.url.params
            assert "pageSize" not in request.url.params
            return httpx.Response(
                200,
                json={
                    "results": [
                        {
                            "id": str(ACCOUNT_ID),
                            "itemId": str(ITEM_ID),
                            "name": "Checking",
                            "balance": "12.34",
                            "currencyCode": "BRL",
                            "updatedAt": "2025-01-01T12:00:00Z",
                        }
                    ],
                    "total": 1,
                },
            )
        if request.url.path == f"/accounts/{ACCOUNT_ID}":
            return httpx.Response(
                200,
                json={
                    "id": str(ACCOUNT_ID),
                    "itemId": str(ITEM_ID),
                    "name": "Checking",
                    "balance": "12.34",
                    "currencyCode": "BRL",
                },
            )
        if request.url.path == "/v2/transactions":
            assert request.url.params["accountId"] == str(ACCOUNT_ID)
            return httpx.Response(
                200,
                json={
                    "results": [
                        {
                            "id": str(ITEM_ID),
                            "accountId": str(ACCOUNT_ID),
                            "amount": "10.25",
                            "date": "2025-01-01T12:00:00Z",
                            "currencyCode": "BRL",
                        }
                    ],
                    "total": 11,
                    "page": 2,
                    "pageSize": 10,
                    "totalPages": 2,
                },
            )
        return httpx.Response(404)

    settings = Settings(
        pluggy_client_id="client",
        pluggy_client_secret="sensitive-value",
        pluggy_item_ids=[ITEM_ID],
    )
    async with httpx.AsyncClient(
        base_url="https://api.pluggy.ai", transport=httpx.MockTransport(handler)
    ) as client:
        pluggy = PluggyClient(settings, client)
        accounts = await pluggy.get_accounts(ITEM_ID)
        transactions = await pluggy.get_transactions(
            account_id=ACCOUNT_ID,
            page=1,
            page_size=10,
        )

    assert accounts[0].balance == Decimal("12.34")
    assert transactions.total is None
    assert transactions.total_pages == 1
    assert transactions.results[0].amount == Decimal("10.25")


async def test_client_rejects_unconfigured_item_before_external_request() -> None:
    settings = Settings(
        pluggy_client_id="client",
        pluggy_client_secret="sensitive-value",
        pluggy_item_ids=[ITEM_ID],
    )
    async with httpx.AsyncClient(
        transport=httpx.MockTransport(lambda _: httpx.Response(200))
    ) as client:
        pluggy = PluggyClient(settings, client)
        with pytest.raises(PluggyUnauthorizedResourceError):
            await pluggy.get_item(ACCOUNT_ID)


async def test_pluggy_status_is_safe_when_unconfigured() -> None:
    from httpx import ASGITransport, AsyncClient

    from app.main import app

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/api/v1/integrations/pluggy/status")

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {
        "status": "not_configured",
        "configured": False,
        "provider": "pluggy",
        "detail": "Pluggy credentials are not configured.",
    }
    assert "secret" not in response.text.lower()


async def test_credit_card_route_is_not_captured_as_account_id() -> None:
    from httpx import ASGITransport, AsyncClient

    from app.main import app

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/api/v1/accounts/credit-cards")

    assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE


async def test_client_renews_api_key_after_unauthorized_response() -> None:
    auth_calls = 0
    account_calls = 0

    async def handler(request: httpx.Request) -> httpx.Response:
        nonlocal auth_calls, account_calls
        if request.url.path == "/auth":
            auth_calls += 1
            return httpx.Response(200, json={"apiKey": f"synthetic-key-{auth_calls}"})
        if request.url.path == f"/accounts/{ACCOUNT_ID}":
            account_calls += 1
            if account_calls == 1:
                return httpx.Response(401)
            return httpx.Response(200, json={"id": str(ACCOUNT_ID), "itemId": str(ITEM_ID)})
        return httpx.Response(404)

    settings = Settings(
        pluggy_client_id="client",
        pluggy_client_secret="sensitive-value",
        pluggy_item_ids=[ITEM_ID],
    )
    async with httpx.AsyncClient(
        base_url="https://api.pluggy.ai", transport=httpx.MockTransport(handler)
    ) as client:
        account = await PluggyClient(settings, client).get_account(ACCOUNT_ID)

    assert account.id == ACCOUNT_ID
    assert auth_calls == 2
    assert account_calls == 2
