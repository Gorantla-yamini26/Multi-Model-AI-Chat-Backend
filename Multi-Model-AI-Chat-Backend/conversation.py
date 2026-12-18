"""Independent conversation objects with a bounded history of five turns."""
from __future__ import annotations

from dataclasses import dataclass, field

MAX_TURNS = 5


@dataclass
class Conversation:
    messages: list[dict[str, str]] = field(default_factory=list)

    def add_turn(self, user_text: str, assistant_text: str) -> None:
        self.messages.extend([
            {"role": "user", "content": user_text},
            {"role": "model", "content": assistant_text},
        ])
        # A turn is one user message plus one assistant response.
        self.messages = self.messages[-(MAX_TURNS * 2):]

    @property
    def turn_count(self) -> int:
        return len(self.messages) // 2
