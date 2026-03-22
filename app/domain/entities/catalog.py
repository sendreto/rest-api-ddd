from dataclasses import dataclass, field
from typing import Optional, List

@dataclass
class Category:
    name: str
    id: Optional[int] = None

@dataclass
class Movie:
    title: str
    description: Optional[str] = None
    release_year: Optional[int] = None
    categories: List[Category] = field(default_factory=list)
    id: Optional[int] = None
