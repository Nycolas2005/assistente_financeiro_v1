from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

import httpx

from app.core.config import Settings
from app.infrastructure.integrations.pluggy.exceptions import (
    PluggyAuthenticationError,
    PluggyConfigurationError,
    PluggyUnavailableError,
)
from app.infrastructure.integrations.pluggy.schemas import PluggyAuthRequest, PluggyAuthResponse

API_KEY_TTL = timedelta(hours=2)


@dataclass(frozen=True)
class TemporaryApiKey:
    value: str
    expires_at: datetime

    @property
    def is_valid(self) -> bool:
        return datetime.now(UTC) < self.expires_at


class PluggyAuthenticator:
    def __init__(self, settings: Settings, client: httpx.AsyncClient) -> None:
        self._settings = settings
        self._client = client
        self._cached_key: TemporaryApiKey | None = None

    def invalidate(self) -> None:
        self._cached_key = None

    async def get_api_key(self) -> str:
        if self._cached_key and self._cached_key.is_valid:
            return self._cached_key.value

        if not self._settings.pluggy_credentials_configured:
            raise PluggyConfigurationError("Pluggy credentials are not configured.")

        try:
            response = await self._client.post(
                "/auth",
                json=PluggyAuthRequest(
                    clientId=self._settings.pluggy_client_id.get_secret_value(),
                    clientSecret=self._settings.pluggy_client_secret.get_secret_value(),
                ).model_dump(by_alias=True),
            )
        except httpx.HTTPError as exc:
            raise PluggyUnavailableError("Pluggy authentication is unavailable.") from exc

        if response.status_code in {401, 403}:
            raise PluggyAuthenticationError("Pluggy rejected the configured credentials.")
        if response.is_error:
            raise PluggyUnavailableError("Pluggy authentication returned an unexpected response.")

        try:
            api_key = PluggyAuthResponse.model_validate(response.json()).api_key
        except (ValueError, TypeError):
            raise PluggyUnavailableError(
                "Pluggy authentication returned an invalid response."
            ) from None

        self._cached_key = TemporaryApiKey(
            value=api_key,
            expires_at=datetime.now(UTC) + API_KEY_TTL,
        )
        return api_key
