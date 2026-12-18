# storage-service · One-Pager

## Responsabilidad

**Único microservicio con base de datos** — es el guardián del estado del sistema. Garantiza idempotencia en el pipeline, persiste ofertas y ejecuciones, y expone los KPIs que alimentan el dashboard.

## Qué NO hace

- No scrapea (eso es scraper-service).
- No puntúa (eso es filter-service).
- No envía notificaciones (eso es notification-service) — solo registra que una oferta fue notificada.

## Stack

- Python 3.12 + FastAPI + Uvicorn · dependencias con **Poetry** (`pyproject.toml` + `poetry.lock`)
- SQLAlchemy 2 (ORM, con Mapped[] types)
- Alembic (migraciones)
- psycopg 3 (driver PostgreSQL)
- Pydantic v2 + pydantic-settings

## Puerto

`8003` — expuesto en `docker-compose.yml` y fijo en el `Dockerfile` (`uvicorn ... --port`).

## Dependencias

- **Externas**: PostgreSQL 16 (gestionada por el propio docker-compose).
- **Internas**: ninguna (lo invocan n8n, notification-service, y el frontend).
- **Infraestructura**: PostgreSQL + volumen persistente para `pgdata`.

## Variables de entorno

| Variable | Default | Descripción |
| --- | --- | --- |
| `DATABASE_URL` | `postgresql+psycopg://practicas:practicas@postgres:5432/practicas_alert` | DSN SQLAlchemy |
| `LOG_LEVEL` | `INFO` | Nivel de logging |

## Arquitectura interna (DDD)

Sigue el mismo patrón DDD que FraudShield: cuatro capas + `kernel`, dependencias siempre hacia adentro
(`interfaces → infrastructure → application → domain → kernel`). `import-linter` (`.importlinter`) lo verifica en CI:
el dominio no importa FastAPI, SQLAlchemy, Pydantic ni httpx, y `application` no importa `infrastructure` ni `interfaces`.
`main.py` es el composition root: instancia adaptadores e inyecta los puertos.

| Capa | Contenido |
| --- | --- |
| `domain` | Aggregates `Oferta` (registro, `mark_as_notified`, `latency_hours`) y `PipelineRun` (invariantes de conteos, `filtering_rate`). VOs `OfertaId`, `OfertaUrl`, `Score`, `Fuente`, `EstadoRun`, `EstadoPipeline`. Servicio de dominio `PipelineHealthPolicy` (semáforo). Puertos `OfertaRepository`, `PipelineRunRepository`. |
| `application` | `OfertaCommandService` (`register_new` idempotente, `mark_notified`), `PipelineRunCommandService`, query services de ofertas, runs y KPIs. Command services `@transactional` que devuelven `Result`. |
| `infrastructure` | SQLAlchemy 2 async (psycopg 3), persistence entities + assemblers, repositorios con `INSERT ... ON CONFLICT DO NOTHING`, Alembic en `migrations/`, settings, logging JSON. |
| `interfaces` | Controllers FastAPI (`/check`, `/save`, `/ofertas`, `/runs`, `/kpis`, `/health`), Resources Pydantic y transform assemblers. |

```
src/storage/
├── application/
│   ├── commandservices/
│   │   ├── oferta_command_service.py
│   │   └── pipeline_run_command_service.py
│   ├── internal/
│   │   ├── commandservices/
│   │   │   ├── oferta_command_service_impl.py
│   │   │   └── pipeline_run_command_service_impl.py
│   │   ├── eventhandlers/
│   │   │   └── domain_event_logger.py
│   │   └── queryservices/
│   │       ├── dashboard_query_service_impl.py
│   │       ├── oferta_query_service_impl.py
│   │       └── pipeline_run_query_service_impl.py
│   └── queryservices/
│       ├── dashboard_query_service.py
│       ├── oferta_query_service.py
│       └── pipeline_run_query_service.py
├── domain/
│   ├── model/
│   │   ├── aggregates/
│   │   │   ├── oferta.py
│   │   │   └── pipeline_run.py
│   │   ├── commands/
│   │   │   ├── mark_oferta_notified_command.py
│   │   │   ├── register_ofertas_command.py
│   │   │   └── register_pipeline_run_command.py
│   │   ├── events/
│   │   │   ├── oferta_notified_event.py
│   │   │   ├── oferta_registered_event.py
│   │   │   └── pipeline_run_registered_event.py
│   │   ├── queries/
│   │   │   ├── check_existing_ofertas_query.py
│   │   │   ├── get_dashboard_kpis_query.py
│   │   │   ├── list_ofertas_query.py
│   │   │   └── list_pipeline_runs_query.py
│   │   └── valueobjects/
│   │       ├── dashboard_kpis.py
│   │       ├── estado_pipeline.py
│   │       ├── estado_run.py
│   │       ├── fuente.py
│   │       ├── oferta_id.py
│   │       ├── oferta_url.py
│   │       ├── ofertas_check_result.py
│   │       └── score.py
│   ├── repositories/
│   │   ├── oferta_repository.py
│   │   └── pipeline_run_repository.py
│   └── services/
│       └── pipeline_health_policy.py
├── infrastructure/
│   ├── config/
│   │   └── settings.py
│   ├── persistence/
│   │   ├── assemblers/
│   │   │   ├── datetime_utils.py
│   │   │   ├── oferta_persistence_assembler.py
│   │   │   └── pipeline_run_persistence_assembler.py
│   │   ├── entities/
│   │   │   ├── oferta_persistence_entity.py
│   │   │   └── pipeline_run_persistence_entity.py
│   │   ├── repositories/
│   │   │   ├── oferta_repository_impl.py
│   │   │   └── pipeline_run_repository_impl.py
│   │   └── session.py
│   └── logging.py
├── interfaces/
│   └── rest/
│       ├── resources/
│       │   ├── dashboard_kpis_resource.py
│       │   ├── oferta_resources.py
│       │   └── pipeline_run_resources.py
│       ├── transform/
│       │   ├── dashboard_kpis_resource_assembler.py
│       │   ├── oferta_resource_from_entity_assembler.py
│       │   ├── pipeline_run_assemblers.py
│       │   └── register_ofertas_command_from_resource_assembler.py
│       ├── exception_handlers.py
│       ├── health_controller.py
│       ├── kpis_controller.py
│       ├── ofertas_controller.py
│       └── runs_controller.py
├── kernel/
│   ├── application/
│   │   ├── result.py
│   │   └── transactional.py
│   ├── domain/
│   │   ├── aggregate.py
│   │   └── event_dispatcher.py
│   └── time.py
└── main.py
```

## Reglas de negocio clave

- **Idempotencia de `/save`**: usa `INSERT ... ON CONFLICT DO NOTHING` con `index_elements=["id"]`. Enviar la misma oferta dos veces no duplica filas ni rompe.
- **`/check` separa nuevos de existentes**: el pipeline llama primero `/check` con los ids del scrape; `/save` después solo con los nuevos. Evita enviar payloads grandes que ya existen.
- **`fecha_deteccion` la asigna storage-service en `/save`**, no scraper-service. Marca el momento en que el sistema **supo** de la oferta, que es distinto de cuándo se publicó.
- **`notificada=false` por default**: notification-service es quien la marca como `true` con `POST /ofertas/{id}/notificada`.

## Semáforo del pipeline (`estado_pipeline` en `/kpis`)

| Valor | Condición |
| --- | --- |
| `ok` | Último run existe y `estado == "ok"` y fue hace ≤ 2 días |
| `warning` | No hay runs registrados, o el último fue hace > 2 días |
| `error` | Último run tiene `estado == "error"` |

## Convenciones

- Formato de error consistente: `{"error": "mensaje"}` en todos los endpoints.
- Health check incluye verificación activa de la conexión a PostgreSQL con `SELECT 1`.
- Migraciones corren automáticamente al levantar el contenedor (`alembic upgrade head && uvicorn`).
