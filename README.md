# PracticasAlert

Pipeline ETL en cuatro microservicios FastAPI que monitorea **practicas.pe** y **Bumeran**, filtra las ofertas de prácticas por un perfil técnico, guarda el historial sin duplicados en PostgreSQL y avisa por **Telegram**. n8n orquesta el flujo diario.

```
n8n ─► scraper-service ─► filter-service ─► storage-service (/check, /save) ─► notification-service ─► Telegram
                                                     ▲                                │
                                                     └──── POST /ofertas/{id}/notificada
```

| Servicio | Puerto | Responsabilidad | Base de datos |
| --- | --- | --- | --- |
| `scraper-service` | 8001 | Extrae y normaliza ofertas; genera `id = sha1(url)[:24]` | No |
| `filter-service` | 8002 | Puntúa por keywords y filtra por `min_score` | No |
| `storage-service` | 8003 | Idempotencia, historial, ejecuciones y KPIs | **PostgreSQL 16** |
| `notification-service` | 8004 | Digest por Telegram y marcado de notificadas | No |

## Arquitectura

Cada servicio sigue **DDD** con las capas `domain` / `application` / `infrastructure` / `interfaces` + `kernel` (mismo patrón que FraudShield). `import-linter` verifica en CI que las dependencias apunten hacia adentro. Detalle en [`docs/one-pager.md`](docs/one-pager.md) y en el C3 de cada servicio (`<servicio>/docs/structurizr.dsl`).

## Stack

Python 3.12 · Poetry · FastAPI · Pydantic v2 · SQLAlchemy 2 async + psycopg 3 · Alembic · httpx · BeautifulSoup · pytest + respx + aiosqlite · ruff · import-linter · Docker Compose · n8n · GitHub Actions.

## Levantar todo con Docker

```bash
docker compose up --build
```

- APIs: `http://localhost:8001/docs` … `http://localhost:8004/docs`
- n8n: `http://localhost:5678`
- Para Telegram, completa `TELEGRAM_BOT_TOKEN` y `TELEGRAM_CHAT_ID` en `notification-service/.env`.

## Desarrollo de un servicio

```bash
cd storage-service
poetry install
cp .env.example .env
poetry run uvicorn storage.main:app --reload --port 8003
```

Paquetes: `storage`, `scraper`, `filtering`, `notification`.

## Calidad

```bash
cd <servicio>
poetry run pytest -q
poetry run lint-imports .importlinter
poetry run ruff check .
```

## Documentación

| Tema | Dónde |
| --- | --- |
| Visión general | `docs/one-pager.md` |
| Mapa de endpoints | `docs/api-contract.md` |
| C1 + C2 | `docs/structurizr.dsl` |
| Modelo de datos | `docs/database.puml` |
| Roadmap y pendientes | `state/pendientes-generales.md` |
| Detalle por servicio | `<servicio>/docs/` y `<servicio>/state/estado.md` |

## Flujo de trabajo

GitFlow (`main` / `develop` protegidas; `feature/*`, `bugfix/*`, `release/*`, `hotfix/*`) y Conventional Commits. Reglas completas en `CLAUDE.md` §8.

---

Kevin Edu Lopez Montalvo · Lima, Perú
