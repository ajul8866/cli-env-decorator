import logging
import sys
from functools import wraps
from typing import Callable, Any

from .io import SupportsWrite
from .terminal import is_terminal, get_terminal_size


def _write_with_check(stream: SupportsWrite, message: str) -> None:
    """Safely write message to a stream, handling potential errors."""
    try:
        stream.write(message)
    except Exception:
        # Silently fail to avoid crashing the application if logging is not possible
        pass


def _get_logger(name: str) -> logging.Logger:
    """Get or create a logger with the given name."""
    return logging.getLogger(f"cli_env_decorator.{name}")


def log_banner(message: str, logger_name: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Decorator to log a banner message for a function's execution.

    This decorator logs a formatted message before and after the execution of
    the decorated function. The message is only logged if the output stream
    is a TTY.

    Args:
        message: The core message to display in the banner.
        logger_name: The name of the logger to use.

    Returns:
        A decorator that can be applied to a callable.
    """
    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            # Early exit if not in an interactive terminal to avoid clutter in logs
            if not is_terminal(sys.stderr):
                return func(*args, **kwargs)

            logger = _get_logger(logger_name)

            # Try getting terminal size, but fall back to a default if it fails
            try:
                term_width = get_terminal_size().columns
            except Exception:
                term_width = 80

            # Construct the pre-execution banner
            padding = 4
            if term_width > len(message) + 2 * padding:
                border = '#' * term_width
                msg_line = f"#{' ' * ((term_width - len(message) - 2) // 2)}{message}{' ' * ((term_width - len(message) - 2) // 2)}#"
                # Adjust for odd length differences
                if len(msg_line) < term_width:
                    msg_line = msg_line[:-1] + ' #'
            else:
                # Fallback for very small terminals
                border = f"## {message} ##"
                msg_line = border

            # Use logger with level INFO to respect user's logging configuration
            logger.info(border)
            logger.info(msg_line)
            logger.info(border)

            try:
                result = func(*args, **kwargs)
            finally:
                # Construct and log the post-execution banner
                logger.info('#' * term_width)

            return result

        return wrapper
    return decorator
