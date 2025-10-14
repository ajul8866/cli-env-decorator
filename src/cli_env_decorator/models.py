from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple, Any


@dataclass
class BannerEntry:
    """Represents a single entry in the banner."""
    key: str
    value: str
    display_name: Optional[str] = None
    color: Optional[str] = None
    style: Optional[str] = None
    
    def __post_init__(self):
        if not self.key:
            raise ValueError("Banner entry key cannot be empty")
        if self.value is None:
            raise ValueError("Banner entry value cannot be None")
    
    @property
    def label(self) -> str:
        """Returns the display label for this entry."""
        return self.display_name or self.key


@dataclass
class BannerContent:
    """Represents the complete content of a banner."""
    title: Optional[str] = None
    entries: List[BannerEntry] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def add_entry(self, entry: BannerEntry) -> None:
        """Add an entry to the banner content."""
        if not isinstance(entry, BannerEntry):
            raise TypeError("Entry must be a BannerEntry instance")
        self.entries.append(entry)
    
    def add_entries(self, entries: List[BannerEntry]) -> None:
        """Add multiple entries to the banner content."""
        for entry in entries:
            self.add_entry(entry)
    
    def get_entry_by_key(self, key: str) -> Optional[BannerEntry]:
        """Find an entry by its key."""
        for entry in self.entries:
            if entry.key == key:
                return entry
        return None
    
    def has_entries(self) -> bool:
        """Check if banner has any entries."""
        return bool(self.entries)
    
    def clear_entries(self) -> None:
        """Clear all entries from the banner."""
        self.entries.clear()


@dataclass
class RenderContext:
    """Context information for banner rendering."""
    terminal_width: int
    content: BannerContent
    config: Dict[str, Any] = field(default_factory=dict)
    colors: Dict[str, str] = field(default_factory=dict)
    styles: Dict[str, str] = field(default_factory=dict)
    
    def __post_init__(self):
        if self.terminal_width <= 0:
            raise ValueError("Terminal width must be positive")
        if not isinstance(self.content, BannerContent):
            raise TypeError("Content must be a BannerContent instance")
    
    def get_color(self, name: str, default: str = 'white') -> str:
        """Get a color by name with fallback."""
        return self.colors.get(name, default)
    
    def get_style(self, name: str, default: str = 'normal') -> str:
        """Get a style by name with fallback."""
        return self.styles.get(name, default)


@dataclass
class StyleConfig:
    """Configuration for banner styling."""
    border_chars: Dict[str, str] = field(default_factory=lambda: {
        'horizontal': '-',
        'vertical': '|',
        'corner': '+',
        'tee': '+'
    })
    padding: int = 1
    separator: str = ' | '
    title_alignment: str = 'center'  # left, center, right
    entry_alignment: str = 'left'    # left, center, right
    show_title: bool = True
    show_border: bool = True
    max_width_ratio: float = 0.9
    
    def __post_init__(self):
        if self.padding < 0:
            raise ValueError("Padding cannot be negative")
        if self.max_width_ratio <= 0 or self.max_width_ratio > 1:
            raise ValueError("Max width ratio must be between 0 and 1")
        if self.title_alignment not in ('left', 'center', 'right'):
            raise ValueError("Invalid title alignment")
        if self.entry_alignment not in ('left', 'center', 'right'):
            raise ValueError("Invalid entry alignment")
    
    def get_border_char(self, position: str) -> str:
        """Get a border character by position."""
        return self.border_chars.get(position, self.border_chars['horizontal'])


@dataclass
class LayoutConfig:
    """Configuration for banner layout."""
    max_entries_per_line: int = 3
    min_entry_width: int = 15
    wrap_entries: bool = True
    compact_mode: bool = False
    
    def __post_init__(self):
        if self.max_entries_per_line <= 0:
            raise ValueError("Max entries per line must be positive")
        if self.min_entry_width <= 0:
            raise ValueError("Min entry width must be positive")
