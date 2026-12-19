# Changelog

Todos los cambios relevantes de PracticasAlert se documentan en este archivo.

El formato sigue [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y el proyecto usa [Versionado Semántico](https://semver.org/lang/es/).

## [0.1.0] - 2026-12-18

Primera versión del backend con arquitectura DDD en los cuatro microservicios.

### Added

- **Monorepo**: `CLAUDE.md`, `README.md`, `docker-compose.yml` (4 servicios + PostgreSQL 16 + n8n), documentación general (one-pager, mapa de API, modelo de datos, C4 contexto y contenedores) y roadmap en `state/pendientes-generales.md`.
- **storage-service**: aggregates `Oferta` y `PipelineRun`, persistencia con SQLAlchemy 2 async + psycopg 3, migración inicial con Alembic, separación de ofertas nuevas con `POST /check`, historial de ejecuciones (`/runs`) y KPIs del pipeline (`/kpis`). 34 tests.
- **scraper-service**: aggregate `ScrapeResult`, adaptadores para practicas.pe y Bumeran con httpx + BeautifulSoup, `OfertaId = sha1(url)[:24]` generado en el dominio. 13 tests.
- **filter-service**: aggregate `FilterCriteria` con un perfil técnico configurable para puntuar y filtrar ofertas. 12 tests.
- **notification-service**: aggregate `NotificationDigest` y notificador de Telegram Bot API vía httpx. 12 tests.
- **Kernel** en cada servicio: `AbstractDomainAggregateRoot`, `Result`, `EventDispatcher`, `@transactional` y reloj inyectable.
- **Reglas de capas** con import-linter (3 contratos por servicio) y formato de error común `{"error": "..."}`.
- **CI** en GitHub Actions: matriz por servicio con `poetry install`, ruff, import-linter y pytest, más `docker build` en paralelo.

[0.1.0]: https://github.com/Lopescamos/practicasalert-backend/releases/tag/v0.1.0
