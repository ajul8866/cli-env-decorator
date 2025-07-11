from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional, Dict, List, Any


@dataclass
class EnvVar:
    """Represents a single environment variable."""
    name: str
    value: str
    group: Optional[str] = None


@dataclass
class DisplayConfig:
    """Configuration for displaying environment variables."""
    show_keys: List[str] = field(default_factory=list)
    hide_keys: List[str] = field(default_factory=list)
    format_template: str = "{key}: {value}"
    max_width: int = 80
    group_separator: str = " | "


@dataclass
class LoadedConfig:
    """Loaded configuration from config file."""
    display: DisplayConfig = field(default_factory=DisplayConfig)
    source_file: str = ".env"
    groups: Dict[str, List[str]] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> LoadedConfig:
        """Create LoadedConfig from dictionary."""
        display_data = data.get("display", {})
        display = DisplayConfig(
            show_keys=display_data.get("show_keys", []),
            hide_keys=display_data.get("hide_keys", []),
            format_template=display_data.get("format_template", "{key}: {value}"),
            max_width=display_data.get("max_width", 80),
            group_separator=display_data.get("group_separator", " | ")
        )
        return cls(
            display=display,
            source_file=data.get("source_file", ".env"),
            groups=data.get("groups", {})
        )
