class CliEnvDecoratorError(Exception):
    """Base exception for the CLI Environment Decorator project."""
    pass


class ConfigurationError(CliEnvDecoratorError):
    """Raised when there's an issue with the configuration."""
    pass


class EnvFileError(CliEnvDecoratorError):
    """Raised when there's an issue reading the environment file."""
    pass


class ValidationError(CliEnvDecoratorError):
    """Raised when validation of environment variables fails."""
    pass


class RenderingError(CliEnvDecoratorError):
    """Raised when there's an issue rendering the decoration."""
    pass


class InteractiveError(CliEnvDecoratorError):
    """Raised when there's an issue in interactive mode."""
    pass


class IoError(CliEnvDecoratorError):
    """Raised when there's an issue with file I/O operations."""
    pass
