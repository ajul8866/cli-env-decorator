from typing import Dict, List, Optional, Any

from .models import BannerContent, BannerEntry, RenderContext, StyleConfig, LayoutConfig
from .renderer import BannerRenderer
from .exceptions import BannerError


class Banner:
    """Main banner class for managing and rendering environment information."""
    
    def __init__(self, 
                 title: Optional[str] = None,
                 style_config: Optional[StyleConfig] = None,
                 layout_config: Optional[LayoutConfig] = None):
        """Initialize banner with optional configurations."""
        self.content = BannerContent(title=title)
        self.style_config = style_config or StyleConfig()
        self.layout_config = layout_config or LayoutConfig()
        self._renderer: Optional[BannerRenderer] = None
    
    def add_entry(self, 
                  key: str,
                  value: str,
                  display_name: Optional[str] = None,
                  color: Optional[str] = None,
                  style: Optional[str] = None) -> None:
        """Add a new entry to the banner."""
        try:
            entry = BannerEntry(
                key=key,
                value=value,
                display_name=display_name,
                color=color,
                style=style
            )
            self.content.add_entry(entry)
        except (ValueError, TypeError) as e:
            raise BannerError(f"Failed to add entry '{key}': {e}")
    
    def add_entries_from_dict(self, 
                              data: Dict[str, str],
                              prefix: str = '',
                              default_color: Optional[str] = None) -> None:
        """Add multiple entries from a dictionary."""
        for key, value in data.items():
            display_key = f"{prefix}:{key}" if prefix else key
            self.add_entry(
                key=key,
                value=value,
                display_name=display_key,
                color=default_color
            )
    
    def remove_entry(self, key: str) -> bool:
        """Remove an entry by key. Returns True if removed."""
        entry = self.content.get_entry_by_key(key)
        if entry:
            self.content.entries.remove(entry)
            return True
        return False
    
    def clear_entries(self) -> None:
        """Clear all entries from the banner."""
        self.content.clear_entries()
    
    def set_title(self, title: str) -> None:
        """Set the banner title."""
        if not title:
            raise ValueError("Title cannot be empty")
        self.content.title = title
    
    def set_metadata(self, metadata: Dict[str, Any]) -> None:
        """Set banner metadata."""
        self.content.metadata.update(metadata)
    
    def get_entry_count(self) -> int:
        """Get the number of entries in the banner."""
        return len(self.content.entries)
    
    def has_entries(self) -> bool:
        """Check if banner has any entries."""
        return self.content.has_entries()
    
    def render(self, terminal_width: int) -> str:
        """Render the banner to a string."""
        if terminal_width <= 0:
            raise ValueError("Terminal width must be positive")
        
        if not self.has_entries():
            return ""
        
        if self._renderer is None:
            self._renderer = BannerRenderer(
                style_config=self.style_config,
                layout_config=self.layout_config
            )
        
        context = RenderContext(
            terminal_width=terminal_width,
            content=self.content,
            config={
                'style': self.style_config.__dict__,
                'layout': self.layout_config.__dict__
            }
        )
        
        try:
            return self._renderer.render(context)
        except Exception as e:
            raise BannerError(f"Failed to render banner: {e}")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert banner to dictionary representation."""
        return {
            'title': self.content.title,
            'entries': [
                {
                    'key': entry.key,
                    'value': entry.value,
                    'display_name': entry.display_name,
                    'color': entry.color,
                    'style': entry.style
                }
                for entry in self.content.entries
            ],
            'metadata': self.content.metadata,
            'style_config': self.style_config.__dict__,
            'layout_config': self.layout_config.__dict__
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Banner':
        """Create banner from dictionary representation."""
        style_config = StyleConfig(**data.get('style_config', {}))
        layout_config = LayoutConfig(**data.get('layout_config', {}))
        
        banner = cls(
            title=data.get('title'),
            style_config=style_config,
            layout_config=layout_config
        )
        
        for entry_data in data.get('entries', []):
            banner.add_entry(**entry_data)
        
        banner.set_metadata(data.get('metadata', {}))
        
        return banner
