from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class DigestSentEvent:
    total_ofertas: int
    visibles: int
    sent_at: datetime
