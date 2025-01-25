"""Custom exceptions for the cli-env-decorator package."""


class CliDecoratorError(Exception):
    """Base exception for the cli-env-decorator package."""


class ConfigError(CliDecoratorError):
    """Raised for errors related to configuration loading or validation."""


class ConfigFileNotFoundError(ConfigError):
    """Raised when a specified configuration file cannot be found."""


class EnvFileNotFoundError(CliDecoratorError):
    """Raised when the environment file cannot be found."""


class DecoratorError(CliDecoratorError):
    """Raised for errors related to the terminal decorator."""
