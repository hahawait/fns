from dataclasses import dataclass
from typing import Any


@dataclass
class APIResponse:
    status: int
    result: Any
