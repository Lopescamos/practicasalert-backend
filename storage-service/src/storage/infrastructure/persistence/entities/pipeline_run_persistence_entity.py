from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Float, Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from storage.infrastructure.persistence.session import Base


class PipelineRunPersistenceEntity(Base):
    __tablename__ = "pipeline_runs"
    __table_args__ = (Index("ix_pipeline_runs_fecha_ejecucion", "fecha_ejecucion"),)

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    fecha_ejecucion: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    ofertas_scrapeadas: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    ofertas_filtradas: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    ofertas_nuevas: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    duracion_segundos: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    estado: Mapped[str] = mapped_column(String(16), nullable=False, default="ok")
