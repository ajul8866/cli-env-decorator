"""Custom exceptions for CLI environment decorator."""


class CLIEnvDecoratorError(Exception):
    """Base exception for CLI environment decorator."""


class ConfigError(CLIEnvDecoratorError):
    """Raised when configuration is invalid."""


class FileError(CLIEnvDecoratorError):
    """Raised when file operations fail."""


class ValidationError(CLIEnvDecoratorError):
    """Raised when validation fails."""


class RenderError(CLIEnvDecoratorError):
    """Raised when rendering fails."""


class TerminalError(CLIEnvDecoratorError):
    """Raised when terminal operations fail."""
