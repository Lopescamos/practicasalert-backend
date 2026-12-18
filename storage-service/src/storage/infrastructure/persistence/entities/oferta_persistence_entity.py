from __future__ import annotations

from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from storage.infrastructure.persistence.session import Base


class OfertaPersistenceEntity(Base):
    __tablename__ = "ofertas"
    __table_args__ = (
        Index("ix_ofertas_fecha_deteccion", "fecha_deteccion"),
        Index("ix_ofertas_fuente", "fuente"),
    )

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    url: Mapped[str] = mapped_column(String(1024), unique=True, nullable=False)
    titulo: Mapped[str] = mapped_column(String(512), nullable=False)
    empresa: Mapped[str] = mapped_column(String(256), nullable=False)
    fecha_publicacion: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    descripcion: Mapped[str] = mapped_column(Text, nullable=False, default="")
    fuente: Mapped[str] = mapped_column(String(32), nullable=False)
    score: Mapped[float | None] = mapped_column(Float, nullable=True)
    fecha_deteccion: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    notificada: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    fecha_notificacion: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
