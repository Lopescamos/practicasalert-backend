# storage-service · Estado

## Estado actual

- **Versión**: 0.1.0
- **Rama estable**: `develop` (aún sin release en `main`)
- **Última modificación**: migración a DDD (domain / application / infrastructure / interfaces + kernel) con Poetry, siguiendo el patrón de FraudShield. Endpoints y contrato JSON sin cambios incompatibles.

### Qué está hecho

- [x] Aggregates `Oferta` (register / mark_as_notified / latency_hours) y `PipelineRun` (invariantes de conteos, filtering_rate).
- [x] VOs `OfertaId`, `OfertaUrl`, `Score`, `Fuente`, `EstadoRun`, `EstadoPipeline`; servicio de dominio `PipelineHealthPolicy`.
- [x] Command services `@transactional` con `Result` (`OfertaCommandService`, `PipelineRunCommandService`) y query services de ofertas, runs y KPIs.
- [x] Repositorios SQLAlchemy 2 async (psycopg 3) con `INSERT ... ON CONFLICT DO NOTHING` y `merge` por PK.
- [x] Eventos de dominio despachados por `EventDispatcher` y registrados como logs JSON.
- [x] Alembic en `migrations/` con la migración `20261113_0001_initial_schema.py`; el contenedor corre `alembic upgrade head` antes de uvicorn.
- [x] Endpoints `/check`, `/save`, `/ofertas`, `/ofertas/{id}/notificada`, `/runs`, `/kpis`, `/health`.
- [x] Errores homogéneos `{"error": "..."}` (422 incluye `detalles`).
- [x] Tests: dominio, application con fakes, API completa sobre SQLite en memoria (aiosqlite) y contrato de capas con import-linter — 34 tests.

## Pendientes específicos

- [ ] Test de integración contra PostgreSQL real con Testcontainers (hoy la integración corre en SQLite).
- [ ] Paginación con `offset`/cursor en `GET /ofertas` y `GET /ofertas/{id}`.
- [ ] `/kpis`: breakdown por fuente y ofertas por día (últimos 30 días) para los charts del dashboard-mfe.
- [ ] `tasa_filtrado` como promedio móvil de 7 días (hoy mira solo el último run).
- [ ] Endpoint `/metrics` (Prometheus).
- [ ] Backup automatizado del volumen `pgdata`.

## Decisiones pendientes

- **Tabla puente `run_ofertas`**: permitiría saber qué ofertas detectó cada run; obliga a que `/save` reciba el `run_id`.
- **Ofertas expiradas**: archivar (`fecha_archivado`) las que superan 30 días desde la publicación vs. moverlas a una tabla histórica.

## Pendientes de documentación

- [ ] Guía de `alembic revision --autogenerate` con la convención `YYYYMMDD_NNNN_<descripcion>.py`.
- [ ] Runbook de restauración de `pgdata`.
