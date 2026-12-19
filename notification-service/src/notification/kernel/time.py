from __future__ import annotations

from datetime import UTC, datetime


def utc_now() -> datetime:
    """Reloj por defecto. Los services lo reciben inyectado para poder fijarlo en tests."""
    return datetime.now(UTC)
