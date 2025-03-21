"""Environment variable loading functionality."""

import os
import logging
from pathlib import Path
from typing import Dict, Any, Optional, Set, List

from dotenv import dotenv_values
from .exceptions import FileError, LoaderError
from .io import read_text_file

logger = logging.getLogger(__name__)


def load_env_file(file_path: Path) -> Dict[str, str]:
    """Load environment variables from a .env file.

    Args:
        file_path: Path to the .env file.

    Returns:
        Dictionary of environment variables.

    Raises:
        FileError: If the file cannot be read.
    """
    if not file_path.is_file():
        raise FileError(f"Environment file not found: {file_path}")

    try:
        # Use dotenv_values to parse the file without modifying os.environ
        env_vars = dotenv_values(str(file_path))
        return dict(env_vars)
    except Exception as e:
        raise LoaderError(f"Failed to load environment file {file_path}: {e}")


def load_env_files(file_paths: List[Path], merge_strategy: str = "override") -> Dict[str, str]:
    """Load environment variables from multiple files.

    Args:
        file_paths: List of paths to .env files.
        merge_strategy: How to merge variables from multiple files.
                      "override" (default): Later files override earlier ones.
                      "keep_first": Keep first occurrence of each variable.

    Returns:
        Merged dictionary of environment variables.
    """
    merged_vars: Dict[str, str] = {}
    seen_vars: Set[str] = set()

    for file_path in file_paths:
        try:
            env_vars = load_env_file(file_path)

            if merge_strategy == "keep_first":
                for key, value in env_vars.items():
                    if key not in seen_vars:
                        merged_vars[key] = value
                        seen_vars.add(key)
            else:  # override strategy
                merged_vars.update(env_vars)

            logger.debug(f"Loaded {len(env_vars)} variables from {file_path}")

        except FileError:
            # Skip missing files silently
            logger.debug(f"Skipping missing environment file: {file_path}")
            continue
        except LoaderError as e:
            logger.warning(f"Error loading environment file {file_path}: {e}")
            continue

    return merged_vars


def load_environment_from_config(config: Dict[str, Any]) -> Dict[str, str]:
    """Load environment variables based on configuration.

    Args:
        config: Configuration dictionary.

    Returns:
        Dictionary of loaded environment variables.
    """
    # Get base directory from config or use current directory
    base_dir = Path(config.get("base_dir", "."))

    # Get environment file paths from config
    env_files = config.get("env_files", [".env"])
    if not isinstance(env_files, list):
        env_files = [env_files]

    # Convert string paths to Path objects
    file_paths = []
    for env_file in env_files:
        file_path = base_dir / env_file
        file_paths.append(file_path)

    # Get merge strategy from config
    merge_strategy = config.get("merge_strategy", "override")
    if merge_strategy not in ["override", "keep_first"]:
        logger.warning(
            f"Invalid merge_strategy '{merge_strategy}'. Using 'override'."
        )
        merge_strategy = "override"

    # Load and merge environment variables
    env_vars = load_env_files(file_paths, merge_strategy)

    return env_vars


def filter_variables(
    env_vars: Dict[str, str], patterns: List[str], case_sensitive: bool = True
) -> Dict[str, str]:
    """Filter environment variables based on patterns.

    Args:
        env_vars: Dictionary of environment variables.
        patterns: List of patterns to match variable names.
        case_sensitive: Whether matching should be case sensitive.

    Returns:
        Filtered dictionary of environment variables.
    """
    import fnmatch

    if not case_sensitive:
        # Convert all keys to lowercase for case-insensitive matching
        lower_vars = {k.lower(): v for k, v in env_vars.items()}
        patterns = [p.lower() for p in patterns]

        filtered = {}
        for pattern in patterns:
            for key, value in lower_vars.items():
                if fnmatch.fnmatch(key, pattern):
                    # Find the original case-sensitive key
                    for orig_key, orig_value in env_vars.items():
                        if orig_key.lower() == key:
                            filtered[orig_key] = orig_value
                            break
        return filtered
    else:
        filtered = {}
        for pattern in patterns:
            for key, value in env_vars.items():
                if fnmatch.fnmatch(key, pattern):
                    filtered[key] = value
        return filtered


def expand_variables(env_vars: Dict[str, str]) -> Dict[str, str]:
    """Expand variables in environment variable values.

    Args:
        env_vars: Dictionary of environment variables.

    Returns:
        Dictionary with expanded variable values.
    """
    expanded = {}
    for key, value in env_vars.items():
        try:
            # Expand variables using os.path.expandvars
            expanded_value = os.path.expandvars(value)
            expanded[key] = expanded_value
        except Exception as e:
            logger.warning(f"Failed to expand variable '{key}': {e}")
            expanded[key] = value

    return expanded


def validate_variables(
    env_vars: Dict[str, str], required_vars: Optional[List[str]] = None
) -> List[str]:
    """Validate that required environment variables are present.

    Args:
        env_vars: Dictionary of environment variables.
        required_vars: List of required variable names.

    Returns:
        List of missing variable names.
    """
    if not required_vars:
        return []

    missing = []
    for var in required_vars:
        if var not in env_vars or not env_vars[var]:
            missing.append(var)

    return missing
