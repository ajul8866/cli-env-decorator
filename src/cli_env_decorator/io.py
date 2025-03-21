"""Input/output utilities for file operations."""

import os
import json
from pathlib import Path
from typing import Any, Dict, Optional, Union

from .exceptions import FileError


def read_text_file(file_path: Union[str, Path]) -> str:
    """Read and return the content of a text file.

    Args:
        file_path: Path to the file to read.

    Returns:
        File content as a string.

    Raises:
        FileError: If the file cannot be read.
    """
    path = Path(file_path)
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except (OSError, IOError) as e:
        raise FileError(f"Failed to read file {path}: {e}")


def write_text_file(file_path: Union[str, Path], content: str) -> None:
    """Write content to a text file.

    Args:
        file_path: Path to the file to write.
        content: Content to write to the file.

    Raises:
        FileError: If the file cannot be written.
    """
    path = Path(file_path)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
    except (OSError, IOError) as e:
        raise FileError(f"Failed to write file {path}: {e}")


def read_json_file(file_path: Union[str, Path]) -> Dict[str, Any]:
    """Read and parse a JSON file.

    Args:
        file_path: Path to the JSON file.

    Returns:
        Parsed JSON data as a dictionary.

    Raises:
        FileError: If the file cannot be read or parsed.
    """
    content = read_text_file(file_path)
    try:
        return json.loads(content)
    except json.JSONDecodeError as e:
        raise FileError(f"Failed to parse JSON from {file_path}: {e}")


def write_json_file(file_path: Union[str, Path], data: Dict[str, Any]) -> None:
    """Write data to a JSON file.

    Args:
        file_path: Path to the JSON file.
        data: Data to write as JSON.

    Raises:
        FileError: If the file cannot be written.
    """
    try:
        content = json.dumps(data, indent=2, sort_keys=True)
    except (TypeError, ValueError) as e:
        raise FileError(f"Failed to serialize data to JSON: {e}")

    write_text_file(file_path, content)


def resolve_path(
    path: Union[str, Path], base_dir: Optional[Union[str, Path]] = None
) -> Path:
    """Resolve a path to an absolute path.

    Args:
        path: Path to resolve.
        base_dir: Base directory for relative paths. Defaults to current working directory.

    Returns:
        Resolved absolute path.
    """
    path_obj = Path(path)

    if path_obj.is_absolute():
        return path_obj

    if base_dir is None:
        base_dir = Path.cwd()
    else:
        base_dir = Path(base_dir)

    return (base_dir / path_obj).resolve()


def ensure_directory(dir_path: Union[str, Path]) -> Path:
    """Ensure a directory exists, creating it if necessary.

    Args:
        dir_path: Path to the directory.

    Returns:
        Path to the directory.

    Raises:
        FileError: If the directory cannot be created.
    """
    path = Path(dir_path)
    try:
        path.mkdir(parents=True, exist_ok=True)
        return path
    except (OSError, IOError) as e:
        raise FileError(f"Failed to create directory {path}: {e}")


def get_file_extension(file_path: Union[str, Path]) -> str:
    """Get the file extension from a path.

    Args:
        file_path: Path to the file.

    Returns:
        File extension (including the dot), or empty string if no extension.
    """
    return Path(file_path).suffix


def get_file_name(file_path: Union[str, Path]) -> str:
    """Get the file name from a path.

    Args:
        file_path: Path to the file.

    Returns:
        File name with extension.
    """
    return Path(file_path).name


def get_file_stem(file_path: Union[str, Path]) -> str:
    """Get the file stem (name without extension) from a path.

    Args:
        file_path: Path to the file.

    Returns:
        File name without extension.
    """
    return Path(file_path).stem


def is_hidden(file_path: Union[str, Path]) -> bool:
    """Check if a file or directory is hidden.

    Args:
        file_path: Path to check.

    Returns:
        True if the file or directory is hidden, False otherwise.
    """
    path = Path(file_path)

    # On Unix-like systems, check if name starts with a dot
    if os.name == "posix":
        return path.name.startswith(".")

    # On Windows, check the file attribute
    if os.name == "nt":
        try:
            import win32api
            import win32con
            attribute = win32api.GetFileAttributes(str(path))
            return attribute & (win32con.FILE_ATTRIBUTE_HIDDEN | win32con.FILE_ATTRIBUTE_SYSTEM)
        except (ImportError, AttributeError):
            # Fallback: check if name starts with a dot
            return path.name.startswith(".")

    # Default: check if name starts with a dot
    return path.name.startswith(".")
