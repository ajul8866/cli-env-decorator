"""Default configuration values for the CLI Environment Decorator."""

DEFAULT_DECORATOR_CONFIG: dict = {
    "env_file": ".env",
    "variables": {
        "include": [],  # List of keys to display. Empty means all.
        "format": {},  # Custom format strings for keys, e.g., {"API_KEY": "Key: [value]"}
        "grouping": False,  # Enables parsing of grouped keys like 'ConnectionStrings:Default'
    },
    "display": {
        "style": "footer",  # Could be 'footer' or 'header'
        "prefix": "[ENV] ",
        "separator": " | ",
        "color": "green",
        "align": "left",
    },
}
