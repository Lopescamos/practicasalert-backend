# filter-service · One-Pager

## Responsabilidad

Recibe una lista de ofertas scrapeadas, asigna un **score de relevancia** en el rango `[0, 1]` a cada una según keywords técnicas del perfil, descarta las que no alcanzan el umbral mínimo (`min_score`) y devuelve las restantes **ordenadas de mayor a menor score**.

## Qué NO hace

- No scrapea nada (eso es scraper-service).
- No persiste ofertas ni configuración (la config vive en variables de entorno, no en BD).
- No decide qué ofertas son nuevas (eso es storage-service).
- No notifica (eso es notification-service).

## Stack

- Python 3.12 + FastAPI + Uvicorn · dependencias con **Poetry** (`pyproject.toml` + `poetry.lock`)
- Pydantic v2 + pydantic-settings
- Zero dependencias externas de runtime (ni HTTP ni BD) — es CPU puro.

## Puerto

`8002` — expuesto en `docker-compose.yml` y fijo en el `Dockerfile` (`uvicorn ... --port`).

## Dependencias

- **Externas**: ninguna.
- **Internas**: ninguna (lo invoca n8n, no otros micros).
- **Infraestructura**: ninguna. Sin base de datos, sin cache.

## Variables de entorno

| Variable | Default | Descripción |
| --- | --- | --- |
| `FILTER_KEYWORDS` | `python,sql,fastapi,etl,power bi,data,automatizacion,airflow,docker,n8n` | Keywords técnicas separadas por coma. Cada coincidencia en `titulo+descripcion` suma al score. |
| `FILTER_MIN_SCORE` | `0.55` | Umbral mínimo para pasar el filtro. Ofertas con `score < min_score` se descartan. |
| `LOG_LEVEL` | `INFO` | Nivel de logging |

## Algoritmo de scoring

```
hits  = cantidad de keywords que aparecen en (titulo + descripcion), case-insensitive
score = hits / total_keywords        → valor en [0, 1] redondeado a 3 decimales
```

Simple e interpretable. Si se quiere evolucionar hacia TF-IDF o un clasificador, el `MatchCalculationStrategyPort` lo permite sin cambiar el router.

## Arquitectura interna (DDD)

Sigue el mismo patrón DDD que FraudShield: cuatro capas + `kernel`, dependencias siempre hacia adentro
(`interfaces → infrastructure → application → domain → kernel`). `import-linter` (`.importlinter`) lo verifica en CI:
el dominio no importa FastAPI, SQLAlchemy, Pydantic ni httpx, y `application` no importa `infrastructure` ni `interfaces`.
`main.py` es el composition root: instancia adaptadores e inyecta los puertos.

| Capa | Contenido |
| --- | --- |
| `domain` | Aggregate `FilterCriteria` (keywords normalizadas, `relevance_of`, `apply`, `override`). Entidad `OfertaCandidata`. VOs `Keyword`, `Score`, `Fuente`. Puerto `FilterCriteriaRepository`. |
| `application` | `FilterCommandService` (aplica el criterio vigente o el override del request), `FilterCriteriaQueryService`. |
| `infrastructure` | `SettingsFilterCriteriaRepository` (lee `FILTER_KEYWORDS` / `FILTER_MIN_SCORE`), settings, logging. |
| `interfaces` | `POST /filter`, `GET /config`, `GET /health`. |

```
src/filtering/
├── application/
│   ├── commandservices/
│   │   └── filter_command_service.py
│   ├── internal/
│   │   ├── commandservices/
│   │   │   └── filter_command_service_impl.py
│   │   └── queryservices/
│   │       └── filter_criteria_query_service_impl.py
│   └── queryservices/
│       └── filter_criteria_query_service.py
├── domain/
│   ├── model/
│   │   ├── aggregates/
│   │   │   └── filter_criteria.py
│   │   ├── commands/
│   │   │   └── filter_ofertas_command.py
│   │   ├── entities/
│   │   │   └── oferta_candidata.py
│   │   ├── queries/
│   │   │   └── get_filter_criteria_query.py
│   │   └── valueobjects/
│   │       ├── fuente.py
│   │       ├── keyword.py
│   │       └── score.py
│   └── repositories/
│       └── filter_criteria_repository.py
├── infrastructure/
│   ├── config/
│   │   └── settings.py
│   ├── criteria/
│   │   └── settings_filter_criteria_repository.py
│   └── logging.py
├── interfaces/
│   └── rest/
│       ├── resources/
│       │   ├── filter_resources.py
│       │   └── oferta_resources.py
│       ├── transform/
│       │   └── filter_assemblers.py
│       ├── exception_handlers.py
│       ├── filter_controller.py
│       └── health_controller.py
├── kernel/
│   ├── application/
│   │   └── result.py
│   ├── domain/
│   │   ├── aggregate.py
│   │   └── event_dispatcher.py
│   └── time.py
└── main.py
```

## Contrato de entrada/salida

- **Entrada**: `FilterRequest { ofertas: OfertaIn[], keywords?: string[], min_score?: float }`
- **Salida**: `OfertaIn[]` — las ofertas que pasaron el filtro, con su `score` asignado, ordenadas desc.
- Los `keywords` y `min_score` de la request son **overrides opcionales** sobre los del `.env`. Útil para experimentos sin redesplegar.

## Modo de fallo

Al ser CPU puro y stateless, no tiene modos de fallo externos. Pydantic rechaza requests mal formados con 422; cualquier otra excepción se captura en el handler global y devuelve 500 con `{"error": "..."}`.
