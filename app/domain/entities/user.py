from dataclasses import dataclass, field
from typing import Optional

@dataclass
class User:
    username: str
    hashed_password: str
    is_active: bool = True
    id: Optional[int] = None
