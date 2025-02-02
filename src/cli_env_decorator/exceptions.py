"""Custom exceptions for the CLI environment decorator."""


class CliDecoratorError(Exception):
    """Base exception for CLI decorator errors."""

    def __init__(self, message: str, details: dict = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}


class ConfigError(CliDecoratorError):
    """Raised when configuration is invalid or cannot be loaded."""
    pass


class FileError(CliDecoratorError):
    """Raised when file operations fail."""
    pass


class InvalidEnvironmentError(CliDecoratorError):
    """Raised when environment variable loading fails."""
    pass


class RendererError(CliDecoratorError):
    """Raised when rendering operations fail."""
    pass


class TerminalError(CliDecoratorError):
    """Raised when terminal operations fail."""
    pass


class ValidationError(CliDecoratorError):
    """Raised when validation fails."""
    pass
