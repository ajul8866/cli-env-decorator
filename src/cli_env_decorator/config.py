"""Configuration management for cli-env-decorator.

This module handles loading and validating configuration from various sources,
supporting profiles and inheritance from defaults.
"""

import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple, Union

from pydantic import BaseModel, Field, validator, Extra

from .defaults import DEFAULT_PROFILE_NAME
from .exceptions import ConfigError, FileError
from .io import read_toml, read_yaml, read_json, find_config_file


class DisplayConfig(BaseModel):
    """Configuration for how environment variables are displayed."""

    show_keys: bool = True
    max_key_width: int = 30
    max_value_width: int = 50
    truncate_value: bool = True
    sort_by: str = "key"
    group_separator: str = "."

    class Config:
        extra = Extra.forbid

    @validator("sort_by")
    def validate_sort_by(cls, v):
        if v not in ["key", "value", "group"]:
            raise ValueError(f"sort_by must be one of 'key', 'value', 'group', got '{v}'")
        return v


class ProfileConfig(BaseModel):
    """Configuration for a specific profile, including sources and display settings."""

    sources: List[Union[str, Dict[str, Any]]] = Field(default_factory=list)
    variables: List[str] = Field(default_factory=list)
    display: Optional[DisplayConfig] = None
    
    class Config:
        extra = Extra.forbid

    @validator("sources", pre=True, always=True)
    def validate_sources(cls, v, values):
        if isinstance(v, str):
            return [v]
        if not isinstance(v, list):
            raise ValueError("sources must be a list of strings or dicts")
        return v


class MainConfig(BaseModel):
    """Main configuration object, potentially containing multiple profiles."""

    profiles: Dict[str, ProfileConfig] = Field(default_factory=dict)
    default_profile: str = DEFAULT_PROFILE_NAME
    display: DisplayConfig = Field(default_factory=DisplayConfig)

    class Config:
        extra = Extra.forbid

    @validator("default_profile")
    def validate_default_profile(cls, v, values):
        profiles = values.get("profiles", {})
        if v and v not in profiles:
            raise ValueError(
                f"default_profile '{v}' is not defined in profiles"
            )
        return v

    def get_profile(self, name: Optional[str] = None) -> ProfileConfig:
        """Get a profile configuration by name, falling back to default."""
        profile_name = name or self.default_profile
        if profile_name not in self.profiles:
            raise ConfigError(f"Profile '{profile_name}' not found")
        return self.profiles[profile_name]


class ConfigLoader:
    """Handles loading configuration from files and environment variables."""

    def __init__(self, project_root: Optional[Path] = None):
        self.project_root = project_root or Path.cwd()
        self._config: Optional[MainConfig] = None
        self._config_file_path: Optional[Path] = None

    def load(
        self,
        config_path: Optional[Union[str, Path]] = None,
        profile: Optional[str] = None,
    ) -> Tuple[MainConfig, str]:
        """Load configuration from file, respecting inheritance.

        Args:
            config_path: Optional path to a specific config file.
            profile: The profile to use.

        Returns:
            A tuple of (MainConfig, effective_profile_name).
        """
        # Find and parse the configuration file
        self._config_file_path = self._find_config_file(config_path)
        config_data = self._load_config_data(self._config_file_path)
        
        # Parse the configuration
        self._config = self._parse_config(config_data)
        
        # Determine effective profile
        effective_profile = profile or self._config.default_profile or DEFAULT_PROFILE_NAME
        
        # Apply inheritance recursively if needed
        self._apply_inheritance(self._config, effective_profile)
        
        # Validate the effective profile exists
        if effective_profile not in self._config.profiles:
            raise ConfigError(f"Profile '{effective_profile}' not found in configuration")
            
        return self._config, effective_profile

    def _find_config_file(self, config_path: Optional[Union[str, Path]]) -> Path:
        """Find the configuration file, searching from project root upwards."""
        if config_path:
            path = Path(config_path)
            if not path.is_absolute():
                path = self.project_root / path
            if not path.is_file():
                raise FileError(f"Configuration file not found at: {path}")
            return path
        
        # Search for common config file names
        config_file = find_config_file(self.project_root)
        if config_file:
            return config_file
            
        raise ConfigError(
            "No configuration file found. Please create a .env-decorator.toml, .env-decorator.yaml, or .env-decorator.json file."
        )

    def _load_config_data(self, config_path: Path) -> Dict[str, Any]:
        """Load configuration data from the given path."""
        try:
            if config_path.suffix.lower() == ".toml":
                return read_toml(config_path)
            elif config_path.suffix.lower() in [".yaml", ".yml"]:
                return read_yaml(config_path)
            elif config_path.suffix.lower() == ".json":
                return read_json(config_path)
            else:
                raise ConfigError(f"Unsupported configuration file format: {config_path.suffix}")
        except Exception as e:
            raise ConfigError(f"Failed to read configuration from {config_path}: {e}") from e

    def _parse_config(self, config_data: Dict[str, Any]) -> MainConfig:
        """Parse the configuration data into a MainConfig object."""
        try:
            return MainConfig(**config_data)
        except Exception as e:
            raise ConfigError(f"Invalid configuration format: {e}") from e
    
    def _apply_inheritance(self, config: MainConfig, profile_name: str):
        """Recursively resolve profile inheritance.
        
        A profile can specify an `extends` key with the name of a parent profile.
        This method resolves these references by merging parent config into child config.
        """
        profiles_to_resolve = set()
        if profile_name not in config.profiles:
            return
            
        self._collect_inheritance_chain(config, profile_name, profiles_to_resolve)
        
        # Resolve profiles in reverse order (parents before children)
        for p_name in sorted(profiles_to_resolve, reverse=True):
            self._resolve_single_inheritance(config, p_name)
    
    def _collect_inheritance_chain(self, config: MainConfig, profile_name: str, visited: Set[str]):
        """Recursively collect all profiles in the inheritance chain."""
        if profile_name in visited or profile_name not in config.profiles:
            return
            
        visited.add(profile_name)
        profile_data = config.profiles[profile_name]
        
        # Check if this profile extends another
        parent_name = getattr(profile_data, 'extends', None)
        if parent_name:
            if parent_name not in config.profiles:
                raise ConfigError(f"Profile '{profile_name}' extends unknown profile '{parent_name}'")
            self._collect_inheritance_chain(config, parent_name, visited)
    
    def _resolve_single_inheritance(self, config: MainConfig, profile_name: str):
        """Resolve inheritance for a single profile by merging parent settings."""
        if profile_name not in config.profiles:
            return
            
        current_profile = config.profiles[profile_name]
        parent_name = getattr(current_profile, 'extends', None)
        
        if not parent_name or parent_name not in config.profiles:
            return
            
        parent_profile = config.profiles[parent_name]
        
        # Start with parent config
        merged_sources = list(parent_profile.sources)
        merged_variables = list(parent_profile.variables)
        merged_display = parent_profile.display or config.display
        
        # Override with child config
        if current_profile.sources:
            merged_sources = current_profile.sources
        if current_profile.variables:
            merged_variables = current_profile.variables
        if current_profile.display:
            # Merge display config dicts
            merged_display_dict = merged_display.dict()
            merged_display_dict.update(current_profile.display.dict(exclude_unset=True))
            merged_display = DisplayConfig(**merged_display_dict)
            
        # Update the profile with merged data
        updated_profile_data = current_profile.dict()
        updated_profile_data['sources'] = merged_sources
        updated_profile_data['variables'] = merged_variables
        updated_profile_data['display'] = merged_display
        
        # Remove the 'extends' key to prevent infinite recursion
        if 'extends' in updated_profile_data:
            del updated_profile_data['extends']
        
        config.profiles[profile_name] = ProfileConfig(**updated_profile_data)

    @property
    def config(self) -> MainConfig:
        """Get the loaded configuration."""
        if self._config is None:
            raise ConfigError("Configuration not loaded. Call load() first.")
        return self._config

    @property
    def config_file_path(self) -> Optional[Path]:
        """Get the path to the configuration file that was loaded."""
        return self._config_file_path
