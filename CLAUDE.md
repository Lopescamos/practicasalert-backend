# CLAUDE.md — PracticasAlert

Reglas globales del monorepo para Claude Code. Este archivo vive en la raíz y aplica a todos los servicios. Cada servicio tiene además su propio `<servicio>/docs/one-pager.md` con su responsabilidad, endpoints y stack específicos.

Autor: Kevin Edu Lopez Montalvo (U20241D958) · Lima, Perú.

---

## 1. Qué es este proyecto

**PracticasAlert** es un pipeline ETL distribuido en cuatro microservicios FastAPI con arquitectura DDD que monitorea portales de empleo peruanos (practicas.pe, Bumeran), filtra ofertas de prácticas pre-profesionales por un perfil técnico configurable, persiste el historial en PostgreSQL para evitar alertas duplicadas y notifica al candidato por Telegram. n8n encadena los cuatro servicios y hace scheduling diario.

Si vas a programar o responder una pregunta sobre el proyecto, lee primero el documento que corresponda; nunca contestes de memoria si la respuesta vive en un `.md`.

### Documentos de referencia

| Tema | Documento |
| --- | --- |
| Visión general, alcance, usuarios, stack | `docs/one-pager.md` |
| Mapa de todos los endpoints del sistema | `docs/api-contract.md` |
| Modelo de datos global | `docs/database.puml` |
| C1 Contexto + C2 Contenedores (C4) | `docs/structurizr.dsl` |
| Pendientes transversales y roadmap | `state/pendientes-generales.md` |
| Detalle de cada microservicio | `<servicio>/docs/one-pager.md` |
| Contrato de API de cada microservicio | `<servicio>/docs/api-contract.md` |
| Componentes internos de cada micro (C3) | `<servicio>/docs/structurizr.dsl` |
| Estado vivo de cada microservicio | `<servicio>/state/estado.md` |

---

## 2. Stack y convenciones generales

- **Lenguaje:** Python 3.12 en los cuatro servicios.
- **Gestor de dependencias:** **Poetry**. Un `pyproject.toml` + `poetry.lock` por servicio (no hay `pyproject.toml` en la raíz). Código en `src/<paquete>/` (`packages = [{ include = "<paquete>", from = "src" }]`).
- **Arquitectura interna:** **DDD** en los cuatro servicios, mismo patrón que FraudShield: `domain` / `application` / `infrastructure` / `interfaces` + `kernel`. Las dependencias apuntan hacia adentro y `import-linter` lo verifica.
- **Framework HTTP:** FastAPI + Pydantic v2 (solo en `interfaces/rest/resources`, con `extra="forbid"` en las entradas). El dominio usa `dataclasses`.
- **Persistencia (solo `storage-service`):** SQLAlchemy 2 async + psycopg 3 + Alembic. PostgreSQL 16, una sola base y un solo esquema.
- **Orquestación:** n8n (no es código del repo; vive en `docker-compose.yml`).
- **Scraping:** httpx + BeautifulSoup + lxml.
- **Notificaciones:** Telegram Bot API vía httpx.
- **Calidad:** pytest + pytest-asyncio + respx + aiosqlite, ruff, import-linter, mypy.
- **Frontend:** repo aparte (microfrontends React + Vite Module Federation). Consume estos endpoints por HTTP; los nombres de campo en español son contrato.

### Nomenclatura

| Qué | Convención | Ejemplo |
| --- | --- | --- |
| Repositorio y carpeta raíz | kebab-case | `practicas-alert` |
| Carpeta del servicio | kebab-case con sufijo `-service` | `scraper-service` |
| Paquete Python | snake_case, nombre del bounded context | `storage`, `scraper`, `filtering`, `notification` |
| Módulos | snake_case | `oferta_command_service_impl.py` |
| Clases | PascalCase | `Oferta`, `OfertaRepositoryImpl`, `OfertaInResource` |
| Aggregate / Command / Query / Event | `<Aggregate>`, `<Verbo><Aggregate>Command`, `List<Aggregates>Query`, `<Aggregate><Pasado>Event` | `RegisterOfertasCommand`, `OfertaNotifiedEvent` |
| Interfaces de servicio / impl | `<Aggregate>CommandService` / `<Aggregate>CommandServiceImpl` | `OfertaQueryService` |
| Persistence entity / assembler | `<Aggregate>PersistenceEntity` / `<Aggregate>PersistenceAssembler` | — |
| Resources Pydantic | `<Algo>InResource`, `<Algo>Resource`, `<Accion>RequestResource` | `SaveRequestResource` |
| Constantes / env vars | MAYÚSCULAS con guion bajo | `DATABASE_URL`, `TELEGRAM_BOT_TOKEN` |
| Tablas | plural, snake_case | `ofertas`, `pipeline_runs` |
| URLs | minúscula, en español, sin prefijo de versión | `/ofertas`, `/runs`, `/kpis` |

Lenguaje ubicuo en **español** (`oferta`, `fuente`, `empresa`, `notificada`) porque es el del contrato JSON; nombres técnicos de métodos en inglés (`register`, `restore`, `apply`).

### Estructura del monorepo

```
practicas-alert/
├── CLAUDE.md                       ← este archivo (se versiona)
├── .claude/                        ← agentes y comandos (LOCAL, no se versiona; ver §4)
├── docs/                           ← documentación general del monorepo (§1)
├── state/
│   └── pendientes-generales.md     ← solo transversal
├── scraper-service/
├── filter-service/
├── storage-service/                ← único con base de datos
├── notification-service/
├── docker-compose.yml              ← 4 micros + Postgres + n8n
├── .github/workflows/ci.yml
└── README.md
```

Forma interna de cada servicio (solo `storage-service` agrega `infrastructure/persistence/`, `migrations/` y `alembic.ini`):

```
<servicio>-service/
├── pyproject.toml · poetry.lock · Dockerfile · .env.example · .importlinter
├── docs/
│   ├── one-pager.md
│   ├── api-contract.md
│   ├── database.puml               ← solo en storage-service
│   └── structurizr.dsl             ← C3
├── state/
│   └── estado.md
├── src/<paquete>/
│   ├── domain/
│   │   ├── model/{aggregates,entities,valueobjects,commands,queries,events}/
│   │   ├── repositories/           ← puertos (Protocol)
│   │   └── services/               ← reglas o puertos del dominio (opcional)
│   ├── application/
│   │   ├── commandservices/        ← interfaces (Protocol)
│   │   ├── queryservices/          ← interfaces (Protocol)
│   │   └── internal/{commandservices,queryservices,eventhandlers,outboundservices}/
│   ├── infrastructure/             ← config, logging, persistence | sources | notifications | storage | criteria
│   ├── interfaces/rest/            ← controllers, exception_handlers, resources/, transform/
│   ├── kernel/                     ← AbstractDomainAggregateRoot, EventDispatcher, Result, @transactional, time
│   └── main.py                     ← composition root: create_app()
└── tests/{unit/domain,unit/application,integration,interfaces/rest,architecture}/
```

---

## 3. Reglas que siempre aplican

1. **La capa `domain` es Python puro**: no importa FastAPI, SQLAlchemy, Pydantic, httpx ni BeautifulSoup. `application` no importa `infrastructure` ni `interfaces`. Lo verifica `import-linter` en CI (`.importlinter` de cada servicio).
2. **Todo command service devuelve `Result[T, ApplicationError]`** y nunca lanza hacia `interfaces`. En `storage-service` además es `@transactional`.
3. **Formato de error consistente** entre los cuatro servicios: `{"error": "mensaje"}` (+ `"detalles"` en 422). `ApplicationError` → HTTP: `validation_error` 422, `not_found` 404, `business_rule_violation` 409, `unavailable` 503, `unexpected` 500. Nunca se devuelven stack traces.
4. **El contrato `OfertaIn` se duplica en los cuatro microservicios** (`src/<paquete>/interfaces/rest/resources/oferta_resources.py`). Fuente de verdad: `storage-service`. No existe `shared-contracts` (agente `contracts`).
5. **Solo `storage-service` toca PostgreSQL.** Los otros tres son stateless.
6. **Idempotencia del pipeline**: `OfertaId = sha1(url)[:24]` lo genera el dominio de `scraper-service`; `storage-service` separa con `POST /check` y persiste con `INSERT ... ON CONFLICT DO NOTHING`.
7. **El tiempo se inyecta** (`clock`) desde `application`; el dominio nunca llama a `datetime.now()`.
8. **Todas las llamadas HTTP salientes** usan `httpx.AsyncClient` con `timeout` explícito. Un portal o Telegram caído no tumba al servicio.
9. **Un microservicio no importa código de otro.** Se comunican por HTTP. El `kernel` se copia, no se comparte.
10. **Variables de entorno** solo en `infrastructure/config/settings.py`; el valor real en `.env` (ignorado). Se versiona `.env.example`.
11. **Migraciones** solo con Alembic en `storage-service/migrations/versions/`, nombre `YYYYMMDD_NNNN_<descripcion>.py`. Nunca se modifica una migración pusheada.
12. **No se crean carpetas que el servicio no necesita** (stateless sin `persistence/` ni `migrations/`).

---

## 4. Agentes por capa — `.claude/agents/`

> `.claude/` es configuración **local** del autor y no se sube al repositorio. Si no la tienes, aplica igualmente las reglas de este archivo.

Cuando se te invoque un agente por nombre (o cuando decidas usarlo), cárgalo y sigue sus instrucciones. El agente conoce **su capa**; para otra capa delega al agente que corresponde.

| Agente | Archivo | Para qué se usa | Lee |
| --- | --- | --- | --- |
| `domain` | `.claude/agents/domain.md` | Aggregates, entities, value objects, commands, queries, eventos de dominio, puertos. Python puro. | `<servicio>/docs/one-pager.md`, `<servicio>/docs/structurizr.dsl`, `database.puml` (storage) |
| `application` | `.claude/agents/application.md` | Command/query services con `Result`, event handlers, puertos de salida (`OfertaSource`, `Notifier`, `OfertaStatusService`). | Lo del agente domain + `<servicio>/docs/api-contract.md` |
| `infrastructure` | `.claude/agents/infrastructure.md` | SQLAlchemy async, Alembic, assemblers, repositorios concretos, clientes httpx, settings, logging. | `storage-service/docs/database.puml`, `<servicio>/docs/one-pager.md` |
| `interfaces` | `.claude/agents/interfaces.md` | Controllers FastAPI, Resources Pydantic, Transform assemblers, mapeo de errores. | `docs/api-contract.md`, `<servicio>/docs/api-contract.md` |
| `tests` | `.claude/agents/tests.md` | Unit de dominio, application con fakes, integración (aiosqlite, respx), controllers con TestClient, `import-linter`. | `<servicio>/docs/api-contract.md`, `<servicio>/state/estado.md` |
| `contracts` | `.claude/agents/contracts.md` | Contrato `OfertaIn` duplicado, `api-contract.md`, compatibilidad con n8n y microfrontends. (Equivale a `events` de FraudShield.) | `docs/api-contract.md`, `docs/structurizr.dsl` |
| `scraping` | `.claude/agents/scraping.md` | Solo `scraper-service`: selectores, fuentes nuevas, fixtures HTML, degradación. (Equivale a `ml` de FraudShield.) | `scraper-service/docs/*`, `scraper-service/state/estado.md` |

Patrón de trabajo de cada agente: abre primero los documentos de su columna "Lee", luego los archivos que va a tocar, responde en pocas líneas antes de proponer cambios y aplica su checklist al terminar.

---

## 5. Slash commands — `.claude/commands/`

| Comando | Archivo | Para qué |
| --- | --- | --- |
| `/nuevo-servicio <nombre> <paquete> <puerto>` | `.claude/commands/nuevo-servicio.md` | Microservicio nuevo con estructura DDD + Poetry, docs/ y state/. |
| `/nuevo-endpoint <servicio> <METODO> <path> <desc>` | `.claude/commands/nuevo-endpoint.md` | Endpoint nuevo recorriendo domain → infrastructure → application → interfaces → tests. |
| `/nueva-migracion <descripcion>` | `.claude/commands/nueva-migracion.md` | Migración Alembic en `storage-service`. |
| `/nuevo-adaptador <servicio> <puerto> <proveedor>` | `.claude/commands/nuevo-adaptador.md` | Adaptador nuevo detrás de un puerto (fuente, canal, repositorio). |

---

## 6. Flujo típico de trabajo

Cuando el usuario pida una feature, sigue este orden:

1. **Ubicar el servicio.** Mira `docs/structurizr.dsl` (C2) para saber cuál micro implementa el cambio.
2. **Abrir `<servicio>/docs/one-pager.md`** y el C3 (`<servicio>/docs/structurizr.dsl`).
3. **Leer `<servicio>/state/estado.md`** antes de tocar código.
4. **Trabajar de adentro hacia afuera:**
   - Agente `domain`: aggregate, value objects, command/query, puerto.
   - Agente `infrastructure`: persistence entity, assembler, repositorio, migración (solo storage) o adaptador HTTP.
   - Agente `application`: command service con `Result` (y `@transactional` en storage), query service, puerto de salida.
   - Agente `interfaces`: resource, transform assembler, controller.
   - Agente `tests`: dominio + application con fakes + controller (camino feliz y al menos un error).
   - Si cruza la frontera de un servicio: agente `contracts`.
5. **Verificar** en el servicio: `poetry run pytest -q`, `poetry run lint-imports .importlinter`, `poetry run ruff check .`.
6. **Actualizar `<servicio>/state/estado.md`** (ver §7) y `api-contract.md` / C3 si cambió algo público o estructural.
7. **Resumen final al usuario:** tres o cuatro líneas, nunca el código completo si ya está en el repo.

---

## 7. Estado vivo por servicio — `state/`

La carpeta `state/` en la raíz del monorepo guarda **solo pendientes transversales** en `pendientes-generales.md`. El estado vivo de cada microservicio vive dentro de su propia carpeta: `<servicio>/state/estado.md`.

### 7.1 Obligaciones

- **Al cerrar cualquier tarea no trivial** (endpoint nuevo listo, migración aplicada, pendiente cerrado, decisión tomada, blocker detectado), el agente que trabajó actualiza `<servicio>/state/estado.md` **antes de responder al usuario**.
- No es opcional: una tarea sin estado actualizado está incompleta.
- Si una tarea toca varios servicios, se actualizan **todos** los archivos afectados.
- Si la tarea toca `docker-compose.yml`, `.github/workflows/`, o varios micros a la vez, se actualiza `state/pendientes-generales.md`.

### 7.2 Formato de `<servicio>/state/estado.md`

```markdown
# <servicio> · Estado

## Estado actual

- **Versión**: <X.Y.Z>
- **Rama estable**: `main` o `develop`
- **Última modificación**: <una línea sobre qué se tocó por último>

### Qué está hecho

- [x] <endpoint o feature cerrado>
- [x] <...>

## Pendientes específicos

- [ ] <tarea próxima>
- [ ] <...>

## Decisiones pendientes

- <decisión abierta — con opciones que se consideran y el trade-off>

## Pendientes de documentación

- [ ] <qué falta documentar de lo que ya está hecho>
```

### 7.3 Formato de `state/pendientes-generales.md`

Una sola vista con tres secciones: `## Roadmap`, `## Pendientes cross-cutting`, `## Decisiones globales pendientes`, `## Decisiones ya tomadas (por qué)`. Nunca duplica un pendiente que ya vive en `<servicio>/state/estado.md`.

### 7.4 Reglas

- El archivo se edita conforme avanza el trabajo: lo cerrado se marca `[x]`, lo nuevo se agrega como `[ ]`.
- Nunca se copia código al estado; solo se nombran los archivos o módulos tocados.
- Pendientes específicos de un servicio van en su `state/estado.md`. Solo cuando toca más de uno (o al repo) se promueve a `state/pendientes-generales.md`.

### 7.5 Flujo típico en una sesión

1. Al empezar: el agente **lee** `<servicio>/state/estado.md` antes de abrir código para saber qué queda pendiente.
2. Al terminar la tarea: el agente **edita** el archivo (marca el pendiente como cerrado, agrega los nuevos que surgieron, documenta decisiones tomadas).
3. Si es parte de un PR, el cambio en `state/` va en el **mismo PR** que el código (commit aparte: `docs(state): update <servicio> after <descripcion>`).

---

## 8. Flujo de trabajo con git y GitHub

### 8.1 Estrategia de ramas (GitFlow)

El repositorio tiene **dos ramas protegidas**:

- **`main`** — solo versiones liberadas. Cada commit en `main` corresponde a un release y lleva un tag (`v0.1.0`, `v0.2.0`…).
- **`develop`** — integración. Aquí entran todas las features aún no liberadas.

Ninguna de las dos acepta push directo: los cambios entran por PR y pasan por CI.

Ramas de trabajo que nacen según el tipo:

| Prefijo | Nace de | Mergea a | Para qué |
| --- | --- | --- | --- |
| `feature/<scope>` | `develop` | `develop` | Funcionalidad nueva. Es el 95 % de las ramas (`feature/storage-service-add-kpis`, `feature/scraper-service-computrabajo-client`). |
| `bugfix/<scope>` | `develop` | `develop` | Corrección de un bug detectado en `develop` antes del release. |
| `release/<version>` | `develop` | `main` **y** `develop` | Preparar una versión (bump, CHANGELOG, pulidos). |
| `hotfix/<scope>` | `main` | `main` **y** `develop` | Arreglo urgente sobre lo que ya salió a producción. |

Reglas:
- Una rama vive para una feature o un cambio coherente. Si crece, se parte.
- Nombres en minúscula, con guiones.
- El `<scope>` sigue las carpetas del monorepo (`storage-service`, `scraper-service`, `monorepo`, `docs`, `compose`, `ci`).
- Las ramas de trabajo se **borran al mergear** (local y remoto).

### 8.2 Convención de commits (Conventional Commits)

Todo commit sigue el formato:

```
<tipo>(<scope>): <resumen en imperativo, ≤72 caracteres>

<cuerpo opcional, explicando "por qué" si no es obvio>
```

Tipos admitidos: `feat`, `fix`, `refactor`, `test`, `docs`, `chore`, `ci`, `perf`, `build`, `style`.

Ejemplos del proyecto:

```
feat(storage-service): add /kpis endpoint with pipeline health semaphore
feat(scraper-service): add computrabajo client with tolerant selectors
fix(notification-service): handle Telegram 429 with exponential backoff
docs(monorepo): add roadmap to state/pendientes-generales.md
chore(deps): bump SQLAlchemy to 2.0.35 in storage-service
ci: add docker build matrix for the 4 services
build(storage-service): run alembic upgrade head on container start
```

**Reglas:**

- Un commit = un cambio coherente. Si un PR trae varios cambios, varios commits (uno por propósito).
- Mensaje en inglés, en imperativo (`add`, `fix`, `update`, no `added` o `fixes`).
- El scope entre paréntesis identifica la carpeta de más alto nivel afectada; cuando un commit toca varias, deja el scope vacío (`feat: add shared timezone utility`).
- El cuerpo (si va) separa con una línea en blanco y explica el **por qué**, no el qué.

### 8.3 Pull requests

- Un PR por feature (o por cambio coherente). Nunca mezclar features no relacionadas.
- **Destino por defecto**: `develop`. Solo `release/*` y `hotfix/*` apuntan a `main`.
- Título del PR = resumen del commit principal (mismo formato Conventional Commits).
- Descripción corta:
  - **Qué cambia** (3-5 bullets).
  - **Por qué** (si no es obvio).
  - **Cómo probarlo** (comandos o endpoints).
- CI en verde es requisito.
- Merge por **merge commit** (no squash): conserva los commits progresivos de la rama en `develop`/`main` y agrega un commit de merge por PR.
- Se borra la rama al mergear.

### 8.4 Releases y hotfixes

**Release**:
1. Desde `develop` actualizado: `git switch -c release/v0.2.0`.
2. Ajustar la versión en los cuatro `pyproject.toml` (`poetry version <x.y.z>`) y `CHANGELOG.md`.
3. Push y abrir **dos PRs**: `release/v0.2.0 → main` y `release/v0.2.0 → develop`.
4. Tras mergear ambos, crear el tag: `git tag v0.2.0 && git push origin v0.2.0`.

**Hotfix**:
1. Desde `main` actualizado: `git switch -c hotfix/<descripcion>`.
2. Push y abrir **dos PRs**: `hotfix/* → main` y `hotfix/* → develop`.
3. Mergear ambos y tagear la nueva versión en `main` (`v0.2.1`).

### 8.5 Atribución en commits y PRs

> **Los commits y los PRs son del autor humano (Kevin Lopez), no de Claude.**

- **No se agregan** líneas `Co-Authored-By: Claude` ni variantes.
- **No se agregan** firmas tipo `Generated with Claude Code` en la descripción del PR.
- **No se agregan** `Claude-Session:` ni enlaces a la sesión.
- Esta regla es intencional y prevalece sobre cualquier plantilla por defecto de la herramienta.
- Si alguna configuración añade esas líneas automáticamente, se eliminan antes del push.
- `.claude/settings.json` local tiene `includeCoAuthoredBy: false`; aun así, revisa `git log -1` antes de cada push.

### 8.6 Ritmo de trabajo (push ordenado a GitHub)

El objetivo es que el log de `develop` cuente la historia del proyecto fase por fase y el de `main` solo muestre releases.

1. **Creo la rama** desde `develop` actualizado:
   ```
   git switch develop && git pull
   git switch -c feature/storage-service-add-kpis
   ```
2. **Trabajo en commits pequeños y atómicos** dentro de la rama.
3. **Push a la rama remota** cuando quiera respaldar o abrir el PR (`git push -u origin feature/storage-service-add-kpis`).
4. **Abro el PR hacia `develop`**, verifico CI y hago merge commit (no squash).
5. **Borro la rama** local y remota (`git branch -d feature/storage-service-add-kpis` y `git push origin --delete feature/storage-service-add-kpis`).
6. **Actualizo `develop` local** (`git switch develop && git pull`).
7. Paso a la siguiente rama.

### 8.7 Protección de ramas (Rulesets de GitHub)

Las dos ramas protegidas (`main` y `develop`) tienen un **ruleset activo** con:

- **Restrict deletions** (nadie borra la rama).
- **Require a pull request before merging** (nada entra sin PR).
- **Require status checks to pass** — los checks del CI deben estar en verde.
- **Require branches to be up to date before merging**.
- **Block force pushes**.

Dos rulesets, uno por rama, con los mismos checks marcados.

### 8.8 CI — triggers acordados

Workflow en `.github/workflows/ci.yml`:

```yaml
on:
  pull_request:
    branches: [develop, main]
  workflow_dispatch:
```

- Corre en **cada PR** hacia `develop` o `main` (y en cada push a la rama del PR).
- No corre en push a ramas de trabajo sin PR.
- `workflow_dispatch` permite lanzarlo a mano desde la pestaña Actions.
- Matriz: cada uno de los 4 servicios corre `poetry install`, `ruff check`, `lint-imports` y `pytest -q`; después `docker build` en jobs paralelos.

### 8.9 Qué nunca va a git

- Archivos `.env` con valores reales (sí `.env.example`).
- `.venv/`, `__pycache__/`, `.pytest_cache/`, `.ruff_cache/`, `.mypy_cache/`, `*.egg-info/`.
- `poetry.lock` **sí** se versiona (builds reproducibles).
- Bases de datos locales, volúmenes de Docker, `pgdata/`.
- Tokens de Telegram, chat IDs reales.
- **La carpeta `.claude/` completa** (agentes, comandos y settings de Claude Code son configuración local del autor) y `CLAUDE.local.md`.
- Zips de entrega y la carpeta `_reference/`.

El `.gitignore` de la raíz ya cubre todo lo anterior.

---

## 9. Qué no hacer

- No escribir código antes de leer los documentos relacionados (`docs/`, C3 y `<servicio>/state/estado.md`).
- No importar frameworks en `domain` ni infraestructura en `application` (rompe `import-linter`).
- No poner reglas de negocio en controllers, repositorios o adaptadores.
- No crear carpetas o capas que el servicio no necesite.
- No compartir código entre servicios: el contrato `OfertaIn` y el `kernel` se duplican adrede.
- No agregar dependencias a mano en el `pyproject.toml`: usa `poetry add` (o `poetry add --group dev`) dentro del servicio y versiona el `poetry.lock`.
- No cambiar un contrato público sin actualizar los `api-contract.md` en el mismo PR (agente `contracts`).
- No escribir secretos en el repositorio, ni en ejemplos.
- No usar `print`: logs JSON con `logging` (`infrastructure/logging.py`).
- No modificar una migración Alembic ya pusheada.
- No tests contra servicios reales (practicas.pe, Bumeran, Telegram, PostgreSQL real). Siempre fakes, respx o aiosqlite.
- No subir `.claude/` al repositorio.
- No responder al usuario con el documento abierto completo; cita lo relevante y continúa.

---

## 10. Contexto del autor

- Proyectos previos en Java/Spring Boot: `therapyconnect-platform`, `SkillSwap-WebServices-Java`, `CreditoTiendas`, `learning-center-platform` (base de la guía de arquitectura por capas + DDD).
- Proyectos previos en Python: `pipeline-contrataciones-peru` (OCDS con SHAP), `fraudshield` (detección de fraude con DDD + Kafka + ML; referencia directa de la estructura de este repo).
- Buscando prácticas pre-profesionales en Lima: Junior Data Engineer, Analista de Automatización, Backend Jr. en fintech, Analista de BI.

PracticasAlert replica deliberadamente la arquitectura DDD de FraudShield (mismas capas, mismo `kernel`, mismos agentes) para que todo el portafolio hable el mismo idioma. La diferencia está en lo que el dominio no necesita: sin Kafka ni Outbox (el pipeline es síncrono y lo orquesta n8n) y con un dominio delgado en los servicios stateless. Frontend en microfrontends con DDD por bounded context.
