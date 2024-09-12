"""Custom exceptions for the cli-env-decorator package."""

from typing import Any, Dict, Optional


cli_env_decorator

class CliEnvDecoratorError(Exception):
    """Base exception class for all cli-env-decorator errors."""

    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None) -> None:
        super().__init__(message)
        self.message = message
        self.details = details or {}


class ConfigurationError(CliEnvDecoratorError):
    """Raised when there is an error in configuration."""
    pass


class FileError(CliEnvDecoratorError):
    """Raised when there is an error accessing or parsing a file."""
    pass


class RenderingError(CliEnvDecoratorError):
    """Raised when there is an error during terminal rendering."""
    pass
