class PluggyIntegrationError(Exception):
    """Base exception for provider failures handled by the API boundary."""


class PluggyAuthenticationError(PluggyIntegrationError):
    """Raised when Pluggy rejects the configured credentials."""


class PluggyConfigurationError(PluggyIntegrationError):
    """Raised when the integration has incomplete configuration."""


class PluggyContractError(PluggyIntegrationError):
    """Raised when Pluggy returns a payload that violates the expected contract."""


class PluggyRequestError(PluggyIntegrationError):
    """Raised when Pluggy rejects a validly formed request."""


class PluggyNotFoundError(PluggyIntegrationError):
    """Raised when a provider resource does not exist."""


class PluggyUnauthorizedResourceError(PluggyIntegrationError):
    """Raised when a resource is outside the configured authorized items."""


class PluggyRateLimitError(PluggyIntegrationError):
    """Raised when the provider rate limit is reached."""


class PluggyUnavailableError(PluggyIntegrationError):
    """Raised when Pluggy cannot be reached or returns an unexpected response."""
