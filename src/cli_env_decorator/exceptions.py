"""Custom exceptions for the CLI environment decorator."""


class CliEnvDecoratorError(Exception):
    """Base exception for CLI environment decorator."""
    pass


class ConfigFileNotFoundError(CliEnvDecoratorError):
    """Raised when configuration file is not found."""
    pass


class InvalidConfigError(CliEnvDecoratorError):
    """Raised when configuration file is invalid."""
    pass


class EnvFileNotFoundError(CliEnvDecoratorError):
    """Raised when environment file is not found."""
    pass


class InvalidEnvFileError(CliEnvDecoratorError):
    """Raised when environment file has invalid format."""
    pass


class TerminalError(CliEnvDecoratorError):
    """Raised when terminal operations fail."""
    pass


class RendererError(CliEnvDecoratorError):
    """Raised when rendering fails."""
    pass


class DisplayError(CliEnvDecoratorError):
    """Raised when display operations fail."""
    pass

class ValidationError(CliEnvDecoratorError):
    """Raised when validation fails."""
    pass