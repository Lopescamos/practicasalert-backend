from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class NotificationReceipt:
    enviadas: int
    no_marcadas: list[str]
    telegram_response: dict[str, Any]
