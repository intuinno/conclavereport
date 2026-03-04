from __future__ import annotations


class ConclaveError(Exception):
    """Base class for runtime errors."""


class ConfigError(ConclaveError):
    pass


class AuthError(ConclaveError):
    pass


class ProviderError(ConclaveError):
    pass


class SearchError(ConclaveError):
    pass


class ValidationError(ConclaveError):
    pass


class ConvergenceError(ConclaveError):
    pass


class ControlConflictError(ConclaveError):
    pass


class PersistenceError(ConclaveError):
    pass


class TelegramGatewayError(ConclaveError):
    pass


class CanceledError(ConclaveError):
    pass
