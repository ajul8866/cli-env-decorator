import os
import sys
from typing import TextIO


class IOManager:
    """Manages input/output operations for the CLI decorator."""

    def __init__(self, input_stream: TextIO = None, output_stream: TextIO = None, error_stream: TextIO = None):
        self.stdin = input_stream or sys.stdin
        self.stdout = output_stream or sys.stdout
        self.stderr = error_stream or sys.stderr

    def write(self, text: str, stream: TextIO = None) -> None:
        """Write text to the specified stream."""
        output_stream = stream or self.stdout
        try:
            output_stream.write(text)
            output_stream.flush()
        except (BrokenPipeError, OSError) as e:
            try:
                output_stream.close()
            except Exception:
                pass
            # Silently ignore pipe errors to prevent "Error: [Errno 32] Broken pipe"
            # This is common when piping to `head` or other commands that close early

    def writeln(self, text: str, stream: TextIO = None) -> None:
        """Write text followed by a newline to the specified stream."""
        self.write(f"{text}\n", stream)

    def read_line(self, prompt: str = "") -> str:
        """Read a line from input with optional prompt."""
        try:
            if prompt:
                self.write(prompt, self.stderr)
            return self.stdin.readline().rstrip("\n")
        except (KeyboardInterrupt, EOFError):
            return ""

    def get_terminal_size(self) -> tuple:
        """Get terminal size (rows, cols)."""
        try:
            rows, cols = os.get_terminal_size()
            return rows, cols
        except OSError:
            # Default size if terminal detection fails
            return 24, 80


def clear_line() -> None:
    """Clear the current terminal line."""
    try:
        print("\033[K", end="")
    except (BrokenPipeError, OSError):
        pass


def move_cursor_up(lines: int = 1) -> None:
    """Move cursor up by specified number of lines."""
    try:
        print(f"\033[{lines}A", end="")
    except (BrokenPipeError, OSError):
        pass
