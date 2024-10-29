"""Custom exceptions for the CLI Env Decorator package."""


class CLIEnvDecoratorError(Exception):
    """Base exception for all CLI Env Decorator errors."""
    pass


class ConfigurationError(CLIEnvDecoratorError):
    """Raised when there's an error in configuration."""
    pass


class EnvironmentLoadError(CLIEnvDecoratorError):
    """Raised when loading environment variables fails."""
    pass


class RenderError(CLIEnvDecoratorError):
    """Raised when rendering the display fails."""
    pass


class InteractiveModeError(CLIEnvDecoratorError):
    """Raised when interactive mode operations fail."""
    pass


class FileAccessError(CLIEnvDecoratorError):
    """Raised when file access operations fail."""
    pass


class TerminalError(CLIEnvDecoratorError):
    """Raised when terminal operations fail."""
    pass
