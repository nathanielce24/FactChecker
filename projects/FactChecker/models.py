from dataclasses import dataclass
from typing import List, Literal, Union

@dataclass
class GeminiContent:
    role: Literal["user", "model"]
    parts: List[str]