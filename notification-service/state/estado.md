# notification-service · Estado

## Estado actual

- **Versión**: 0.1.0
- **Rama estable**: `develop` (aún sin release en `main`)
- **Última modificación**: migración a DDD (domain / application / infrastructure / interfaces + kernel) con Poetry, siguiendo el patrón de FraudShield. Endpoints y contrato JSON sin cambios incompatibles.

### Qué está hecho

- [x] Aggregate `NotificationDigest` (tope de 10 visibles + "y N más", `mark_sent`, `DigestSentEvent`).
- [x] `DigestMessageComposer` (qué se envía) separado de `TelegramNotifier` (cómo se transporta).
- [x] Puertos `Notifier` y `OfertaStatusService`; adaptador `HttpOfertaStatusService` → storage-service.
- [x] `POST /notify` (503 si Telegram no está configurado o falla; respuesta incluye `no_marcadas`), `GET /health`.
- [x] Tests: dominio, application con fakes, adaptadores con respx y controller — 12 tests.

## Pendientes específicos

- [ ] Reintento con backoff ante 429 de Telegram.
- [ ] Escapar caracteres especiales de Markdown en títulos (`_`, `*`, `[`).
- [ ] Segundo canal opcional (webhook de Power Automate) como otro adaptador de `Notifier`.

## Decisiones pendientes

- **Reintentar el marcado en storage**: hoy es best-effort y se reporta en `no_marcadas`; evaluar si n8n debe reintentarlo.

## Pendientes de documentación

- [ ] Guía de creación del bot en BotFather y obtención del `chat_id`.
