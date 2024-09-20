from dataclasses import dataclass


@dataclass(frozen=True)
class DisplaySegment:
    content: str
    width: int
    style: str

    def __post_init__(self):
        if not self.content:
            raise ValueError("Content cannot be empty")
        if self.width <= 0:
            raise ValueError("Width must be positive")
        if self.content.isspace():
            raise ValueError("Content cannot be only whitespace")
