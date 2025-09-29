"""Data models for the cli-env-decorator package.

This module defines the core data structures used throughout the application.
These models use Pydantic for data validation and settings management,
ensuring type safety and clear configuration definitions.
"""

import os
from typing import Dict, List, Optional
from pydantic import BaseModel, Field, validator


class DecorationConfig(BaseModel):
    """Configuration for which environment variables to display.

    Attributes:
        keys: A list of environment variable keys to display.
        group: A prefix for grouping variables, used for .NET-style
               connection strings like 'ConnectionStrings:'.
    """

    keys: List[str] = Field(default_factory=list)
    group: Optional[str] = None


class DecoratorConfig(BaseModel):
    """Main configuration class for the CLI environment decorator.

    This model holds all user-configurable settings, from file paths to
    display options. It validates the provided configuration and provides
 sensible defaults.

    Attributes:
        source_file: Path to the file containing environment variables (e.g., '.env').
        decoration: Specific configuration for selecting and grouping variables.
        display: Configuration for the visual appearance of the decoration.
    """

    source_file: Optional[str] = None
    decoration: DecorationConfig = Field(default_factory=DecorationConfig)
    display: Optional[Dict] = Field(default_factory=dict)

    @validator('source_file')
    def source_file_must_exist(cls, v):
        """Validate that the source file exists, if it is provided.

        Args:
            v: The value of the source_file field.

        Returns:
            The validated path.

        Raises:
            ValueError: If the provided path is not an existing file.
        """
        if v is not None and not os.path.isfile(v):
            raise ValueError(f'Source file not found: {v}')
        return v


class EnvEntry(BaseModel):
    """Represents a single environment variable key-value pair.

    This is a simple, immutable model to ensure clean handling of
    environment data throughout the application.

    Attributes:
        key: The name of the environment variable.
        value: The value of the environment variable.
    """

    key: str
    value: str
