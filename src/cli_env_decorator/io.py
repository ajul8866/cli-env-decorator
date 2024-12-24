"""Input/Output utilities for cli-env-decorator.

This module provides a centralized layer for all terminal input and output
operations, abstracting away direct calls to `print()` and `input()` and
allowing for better testability and consistent behavior.
"""
from __future__ import annotations

import sys
from typing import Any, Optional

from .terminal import Terminal


class IO:
    """Handles all input/output operations for the application."""

    def __init__(self, terminal: Optional[Terminal] = None):
        """Initialize the IO handler.
        
        Args:
            terminal: An optional Terminal instance for output.
                      If None, output goes to sys.stdout.
        """
        self.terminal = terminal
        self._stdout = sys.stdout
        self._stderr = sys.stderr

    def write(self, text: str, *, file: Optional[Any] = None) -> None:
        """Write text to a file stream (defaults to stdout).
        
        Args:
            text: The text to write.
            file: The file stream to write to. Defaults to sys.stdout.
        """
        output_stream = file or self._stdout
        try:
            output_stream.write(text)
            output_stream.flush()
        except Exception as e:
            # As a last resort, write to stderr if stdout fails
            if output_stream is not self._stderr:
                self._stderr.write(f"Error writing to output: {e}\n")
                self._stderr.write(text)
                self._stderr.flush()
            else:
                # If even stderr fails, we can't do much
                pass

    def writeln(self, text: str, *, file: Optional[Any] = None) -> None:
        """Write text to a file stream followed by a newline.
        
        Args:
            text: The text to write.
            file: The file stream to write to. Defaults to sys.stdout.
        """
        self.write(f"{text}\n", file=file)

    def prompt(self, prompt: str, default: Optional[str] = None) -> str:
        """Prompt the user for input from stdin.
        
        Args:
            prompt: The message to display to the user.
            default: An optional default value if the user just presses Enter.
            
        Returns:
            The string entered by the user, or the default value.
        """
        try:
            if default:
                full_prompt = f"{prompt} [{default}]: "
            else:
                full_prompt = f"{prompt}: "
            self.write(full_prompt)
            
            user_input = sys.stdin.readline()
            
            if not user_input:  # EOF
                return default or ""
                
            user_input = user_input.strip("\n")
            
            return user_input if user_input else (default or "")
        except (EOFError, KeyboardInterrupt):
            return default or ""
        except Exception:
            # Fail gracefully, returning default if available
            return default or ""

    def display_error(self, message: str) -> None:
        """Display an error message to stderr.
        
        Args:
            message: The error message to display.
        """
        self.writeln(f"Error: {message}", file=self._stderr)

    def display_success(self, message: str) -> None:
        """Display a success message.
        
        Args:
            message: The success message to display.
        """
        if self.terminal:
            self.writeln(self.terminal.success(message))
        else:
            self.writeln(message)

    def display_warning(self, message: str) -> None:
        """Display a warning message to stderr.
        
        Args:
            message: The warning message to display.
        """
        if self.terminal:
            self.writeln(self.terminal.warning(message), file=self._stderr)
        else:
            self.writeln(f"Warning: {message}", file=self._stderr)

    def display_info(self, message: str) -> None:
        """Display an informational message.
        
        Args:
            message: The info message to display.
        """
        if self.terminal:
            self.writeln(self.terminal.info(message))
        else:
            self.writeln(message)
