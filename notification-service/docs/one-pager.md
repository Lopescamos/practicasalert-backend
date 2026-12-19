# notification-service · One-Pager

## Responsabilidad

Recibe la lista de ofertas nuevas y filtradas, arma un mensaje resumen en Markdown, lo envía por **Telegram Bot API** al chat del candidato y notifica a storage-service para marcar cada oferta como ya notificada.

## Qué NO hace

- No scrapea, no filtra, no persiste ofertas.
- No decide qué ofertas enviar — recibe la lista final del pipeline.
- No mantiene historial propio de notificaciones (lo hace storage-service con el flag `notificada`).

## Stack

- Python 3.12 + FastAPI + Uvicorn · dependencias con **Poetry** (`pyproject.toml` + `poetry.lock`)
- httpx (async HTTP client, para Telegram Bot API y storage-service)
- Pydantic v2 + pydantic-settings

## Puerto

`8004` — expuesto en `docker-compose.yml` y fijo en el `Dockerfile` (`uvicorn ... --port`).

## Dependencias

- **Externas**: Telegram Bot API (`https://api.telegram.org`).
- **Internas**: `storage-service` — llama `POST /ofertas/{id}/notificada` después de cada envío.
- **Infraestructura**: ninguna. No usa base de datos.

## Variables de entorno

| Variable | Default | Descripción |
| --- | --- | --- |
| `TELEGRAM_BOT_TOKEN` | *(vacío)* | Token obtenido de BotFather. **Obligatorio.** |
| `TELEGRAM_CHAT_ID` | *(vacío)* | Chat del candidato. **Obligatorio.** |
| `STORAGE_SERVICE_URL` | `http://storage-service:8003` | Base URL de storage-service (por nombre de contenedor en Docker) |
| `LOG_LEVEL` | `INFO` | Nivel de logging |

Si `TELEGRAM_BOT_TOKEN` o `TELEGRAM_CHAT_ID` están vacíos, `POST /notify` devuelve **503 Service Unavailable** con `{"error": "..."}` — el servicio no se cae, pero rechaza la operación.

## Arquitectura interna (DDD)

Sigue el mismo patrón DDD que FraudShield: cuatro capas + `kernel`, dependencias siempre hacia adentro
(`interfaces → infrastructure → application → domain → kernel`). `import-linter` (`.importlinter`) lo verifica en CI:
el dominio no importa FastAPI, SQLAlchemy, Pydantic ni httpx, y `application` no importa `infrastructure` ni `interfaces`.
`main.py` es el composition root: instancia adaptadores e inyecta los puertos.

| Capa | Contenido |
| --- | --- |
| `domain` | Aggregate `NotificationDigest` (tope de 10 ofertas visibles, `mark_sent`, `DigestSentEvent`). Entidad `OfertaNotificable`. VOs `Score`, `Fuente`, `NotificationReceipt`. |
| `application` | `NotificationCommandService`; `DigestMessageComposer` (qué se envía); puertos `Notifier` y `OfertaStatusService`. |
| `infrastructure` | `telegram/TelegramNotifier` (cómo se transporta), `HttpOfertaStatusService` → storage-service. |
| `interfaces` | `POST /notify`, `GET /health`. |

```
src/notification/
├── application/
│   ├── commandservices/
│   │   └── notification_command_service.py
│   └── internal/
│       ├── commandservices/
│       │   └── notification_command_service_impl.py
│       ├── eventhandlers/
│       │   └── domain_event_logger.py
│       ├── notifications/
│       │   └── digest_message_composer.py
│       └── outboundservices/
│           ├── notifications/
│           │   └── notifier.py
│           └── storage/
│               └── oferta_status_service.py
├── domain/
│   └── model/
│       ├── aggregates/
│       │   └── notification_digest.py
│       ├── commands/
│       │   └── notify_ofertas_command.py
│       ├── entities/
│       │   └── oferta_notificable.py
│       ├── events/
│       │   └── digest_sent_event.py
│       └── valueobjects/
│           ├── fuente.py
│           ├── notification_receipt.py
│           └── score.py
├── infrastructure/
│   ├── config/
│   │   └── settings.py
│   ├── notifications/
│   │   └── telegram/
│   │       └── telegram_notifier.py
│   ├── storage/
│   │   └── http_oferta_status_service.py
│   └── logging.py
├── interfaces/
│   └── rest/
│       ├── resources/
│       │   ├── notify_resources.py
│       │   └── oferta_resources.py
│       ├── transform/
│       │   └── notify_assemblers.py
│       ├── exception_handlers.py
│       ├── health_controller.py
│       └── notify_controller.py
├── kernel/
│   ├── application/
│   │   └── result.py
│   ├── domain/
│   │   ├── aggregate.py
│   │   └── event_dispatcher.py
│   └── time.py
└── main.py
```

## Formato del mensaje

Markdown, truncado a las 10 ofertas más relevantes para respetar el límite de 4096 chars de Telegram:

```
*PracticasAlert* — N ofertas nuevas

• [Título de la oferta](url) — Empresa (score 0.87)
• [Título de la oferta](url) — Empresa (score 0.81)
...

_y K más…_   (solo si hubieron > 10)
```

`parse_mode=Markdown` + `disable_web_page_preview=true`.

## Modo de fallo tolerante

- Si el envío a Telegram falla, `POST /notify` devuelve 500 — n8n puede reintentar.
- Si el envío a Telegram funciona pero `POST /ofertas/{id}/notificada` falla para alguna oferta, **no se aborta**: se loguea el fallo en JSON y se continúa con la siguiente. La oferta quedará como `notificada=false` en storage; el próximo ciclo del pipeline la volverá a tomar como "pendiente de notificar". Es un trade-off a favor de no perder un envío ya exitoso a Telegram.

## Convenciones

- Formato de error consistente: `{"error": "mensaje"}`.
- Logs JSON por línea: `{"service": "notification", "enviadas": N, "status": "ok"}`.
