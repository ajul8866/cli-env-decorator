"""Exception classes for CLI environment decorator."""


class CliEnvDecoratorError(Exception):
    """Base exception class for all CLI environment decorator errors."""
    pass


class ConfigError(CliEnvDecoratorError):
    """Raised when there is an error in configuration."""
    pass


class FileLoadError(CliEnvDecoratorError):
    """Raised when there is an error loading a file."""
    pass


class RenderError(CliEnvDecoratorError):
    """Raised when there is an error rendering the output."""
    pass


class TerminalError(CliEnvDecoratorError):
    """Raised when there is an error with terminal operations."""
    pass


class InteractiveError(CliEnvDecoratorError):
    """Raised when there is an error in interactive mode."""
    pass
