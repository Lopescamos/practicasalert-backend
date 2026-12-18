# scraper-service · One-Pager

## Responsabilidad

Extrae ofertas de prácticas pre-profesionales de los portales peruanos **practicas.pe** y **Bumeran**, las normaliza a un shape JSON común (`OfertaIn`) y las devuelve en una sola respuesta. Es el **primer paso** del pipeline ETL.

## Qué NO hace

- No filtra ofertas por relevancia (eso lo hace filter-service).
- No persiste nada (no tiene base de datos).
- No notifica a nadie.
- No sabe qué ofertas son nuevas o repetidas (eso lo decide storage-service con el hash del URL).

## Stack

- Python 3.12 + FastAPI + Uvicorn · dependencias con **Poetry** (`pyproject.toml` + `poetry.lock`)
- httpx (async HTTP client) con User-Agent identificable
- BeautifulSoup + lxml (parsing HTML)
- Pydantic v2 solo en `interfaces/rest/resources` (el dominio usa dataclasses)

## Puerto

`8001` — expuesto en `docker-compose.yml` y fijo en el `Dockerfile` (`uvicorn ... --port`).

## Dependencias

- **Externas**: practicas.pe (HTML público), Bumeran (HTML público). Sin autenticación.
- **Internas**: ninguna. No llama a otros microservicios.
- **Infraestructura**: ninguna. No usa base de datos ni cola.

## Variables de entorno

| Variable | Default | Descripción |
| --- | --- | --- |
| `SCRAPER_PRACTICAS_PE_URL` | `https://www.practicas.pe/trabajos-practicas` | Página de listado a scrapear |
| `SCRAPER_BUMERAN_URL` | `https://www.bumeran.com.pe/empleos-practicantes.html` | Página de listado a scrapear |
| `SCRAPER_USER_AGENT` | `PracticasAlertBot/0.1` | UA que se identifica en las peticiones |
| `SCRAPER_TIMEOUT_SECONDS` | `15.0` | Timeout por request HTTP |
| `LOG_LEVEL` | `INFO` | Nivel de logging |

## Arquitectura interna (DDD)

Sigue el mismo patrón DDD que FraudShield: cuatro capas + `kernel`, dependencias siempre hacia adentro
(`interfaces → infrastructure → application → domain → kernel`). `import-linter` (`.importlinter`) lo verifica en CI:
el dominio no importa FastAPI, SQLAlchemy, Pydantic ni httpx, y `application` no importa `infrastructure` ni `interfaces`.
`main.py` es el composition root: instancia adaptadores e inyecta los puertos.

| Capa | Contenido |
| --- | --- |
| `domain` | Aggregate `ScrapeResult` (deduplica por id, registra fuentes caídas, `ScrapeCompletedEvent`). Entidad `OfertaScrapeada` (`from_listing` genera `OfertaId = sha1(url)[:24]`). VOs `OfertaId`, `OfertaUrl`, `Fuente`. |
| `application` | `ScrapeCommandService` (fuentes en paralelo con `asyncio.gather`, una caída no tumba el ciclo). Puerto de salida `OfertaSource` + DTO `RawListing`. |
| `infrastructure` | `HtmlListingSource` (httpx + BeautifulSoup tolerante) y un adaptador por portal: `practicas_pe/PracticasPeSource`, `bumeran/BumeranSource`. |
| `interfaces` | `GET /scrape` (body `OfertaIn[]`, header `X-Fuentes-Fallidas`), `GET /health`. |

```
src/scraper/
├── application/
│   ├── commandservices/
│   │   └── scrape_command_service.py
│   └── internal/
│       ├── commandservices/
│       │   └── scrape_command_service_impl.py
│       ├── eventhandlers/
│       │   └── domain_event_logger.py
│       └── outboundservices/
│           └── sources/
│               ├── oferta_source.py
│               └── raw_listing.py
├── domain/
│   └── model/
│       ├── aggregates/
│       │   └── scrape_result.py
│       ├── commands/
│       │   └── run_scrape_command.py
│       ├── entities/
│       │   └── oferta_scrapeada.py
│       ├── events/
│       │   └── scrape_completed_event.py
│       └── valueobjects/
│           ├── fuente.py
│           ├── oferta_id.py
│           └── oferta_url.py
├── infrastructure/
│   ├── config/
│   │   └── settings.py
│   ├── sources/
│   │   ├── bumeran/
│   │   │   └── bumeran_source.py
│   │   ├── practicas_pe/
│   │   │   └── practicas_pe_source.py
│   │   ├── html_source.py
│   │   └── http_client.py
│   └── logging.py
├── interfaces/
│   └── rest/
│       ├── resources/
│       │   └── oferta_resources.py
│       ├── transform/
│       │   └── oferta_resource_from_entity_assembler.py
│       ├── exception_handlers.py
│       ├── health_controller.py
│       └── scrape_controller.py
├── kernel/
│   ├── application/
│   │   └── result.py
│   ├── domain/
│   │   ├── aggregate.py
│   │   └── event_dispatcher.py
│   └── time.py
└── main.py
```

## Contrato de salida

Devuelve un array de `OfertaIn`. El `id` es el **hash SHA1 del URL** (24 chars), lo que garantiza idempotencia aguas abajo sin coordinación.

## Modo de fallo

Si uno de los dos clientes falla (timeout, 5xx, HTML inesperado), el servicio **no se cae**: loguea el error en formato JSON y continúa con los resultados del otro cliente. Solo devuelve 500 si fallan ambos.

## Convenciones de robustez

- **Selectores CSS tolerantes**: cada card que no parsea se ignora silenciosamente (`except Exception: continue`) para no tumbar todo el scrape por una card mal formada.
- **Sin estado entre requests**: cada llamada a `/scrape` es independiente.
- **Deduplicación por hash del URL**: si la misma oferta aparece en ambos portales, se devuelve una sola vez.
