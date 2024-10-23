"""Environment variable loading logic."""
import os
from pathlib import Path
from typing import Dict, Any, Optional

from cli_env_decorator.exceptions import FileNotFoundError, FileLoadError


def parse_env_line(line: str) -> tuple[str, str] | None:
    """Parse a single line from an env file.

    Args:
        line: A line from the environment file

    Returns:
        A tuple of (key, value) if the line is a valid assignment,
        None if the line is a comment or empty.
    """
    line = line.strip()
    if not line or line.startswith('#'):
        return None

    if '=' not in line:
        return None

    key, value = line.split('=', 1)
    # Remove surrounding quotes if present
    if (value.startswith('"') and value.endswith('"')) or (
        value.startswith("'") and value.endswith("'")
    ):
        value = value[1:-1]

    return key.strip(), value.strip()


def load_dotenv(
    file_path: Path | str,
    encoding: str = "utf-8",
) -> Dict[str, Any]:
    """Load environment variables from a .env file.

    Args:
        file_path: Path to the .env file
        encoding: File encoding (default: utf-8)

    Returns:
        Dictionary of environment variables

    Raises:
        FileNotFoundError: If the file doesn't exist
        FileLoadError: If there's an error reading the file
    """
    file_path = Path(file_path)
    if not file_path.exists():
        raise FileNotFoundError(f"Environment file not found: {file_path}")

    env_vars: Dict[str, Any] = {}
    try:
        with open(file_path, encoding=encoding) as f:
            for line_num, line in enumerate(f, 1):
                result = parse_env_line(line)
                if result:
                    key, value = result
                    # Handle nested .NET-style keys (e.g., ConnectionStrings:DefaultConnection)
                    if ':' in key:
                        parts = key.split(':')
                        current = env_vars
                        for part in parts[:-1]:
                            if part not in current:
                                current[part] = {}
                            current = current[part]
                        current[parts[-1]] = value
                    else:
                        env_vars[key] = value
    except (OSError, UnicodeDecodeError) as e:
        raise FileLoadError(f"Error loading environment file: {e}") from e

    return env_vars


def get_env_file_path(
    file_path: Optional[str | Path] = None,
    search_paths: Optional[list[Path]] = None,
) -> Path:
    """Find the environment file.

    Args:
        file_path: Explicit path to look for
        search_paths: List of directories to search in

    Returns:
        Path to the environment file

    Raises:
        FileNotFoundError: If no environment file is found
    """
    if file_path:
        path = Path(file_path)
        if path.exists():
            return path
        raise FileNotFoundError(f"Environment file not found: {file_path}")

    # Default search locations
    if search_paths is None:
        search_paths = [
            Path.cwd(),
            Path.cwd() / ".env",
            Path.cwd() / "config",
            Path.home(),
        ]

    # Try common .env file names
    env_names = [".env", "environment", "env", ".env.local"]

    for search_path in search_paths:
        for env_name in env_names:
            test_path = search_path / env_name if search_path.is_dir() else search_path
            if test_path.exists() and test_path.is_file():
                return test_path

    raise FileNotFoundError(
        "No environment file found. Please specify a file path or ensure one exists in the search paths."
    )
