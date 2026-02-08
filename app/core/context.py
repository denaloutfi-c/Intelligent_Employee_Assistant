from dataclasses import dataclass
from typing import Optional


@dataclass
class UserContext:
    user_id: int
    role: str
    department_id: Optional[int] = None
    manager_id: Optional[int] = None
