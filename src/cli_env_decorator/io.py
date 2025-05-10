"""Handles input/output operations with basic styling."""

import sys
from typing import TextIO


class IO:
    """A simple wrapper for standard I/O with basic styling support."""

    def __init__(self, input_stream: TextIO = sys.stdin, output_stream: TextIO = sys.stdout) -> None:
        """Initialize the IO handler.

        Args:
            input_stream: The stream to read input from.
            output_stream: The stream to write output to.
        """
        self._input = input_stream
        self._output = output_stream

    def ask(self, prompt: str) -> str:
        """Ask the user for input.

        Args:
            prompt: The message to display to the user.

        Returns:
            The string entered by the user.
        """
        self.write(prompt, end="")
        return self._input.readline().strip()

    def write(self, text: str, *, end: str = "\n") -> None:
        """Write text to the output stream.

        Args:
            text: The text to write.
            end: The string to append after the text.
        """
        self._output.write(f"{text}{end}")
        self._output.flush()

    def success(self, text: str) -> None:
        """Write a success message.

        Args:
            text: The message to display.
        """
        self.write(f"[SUCCESS] {text}")

    def warn(self, text: str) -> None:
        """Write a warning message.

        Args:
            text: The message to display.
        """
        self.write(f"[WARN] {text}", file=sys.stderr)

    def error(self, text: str) -> None:
        """Write an error message.

        Args:
            text: The message to display.
        """
        self.write(f"[ERROR] {text}", file=sys.stderr)

    def write_line(self, text: str = "") -> None:
        """Write a single line.

        Args:
            text: The text to write.
        """
        self.write(text)
