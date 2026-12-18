# scraper-service · Contrato de API

Base URL: `http://scraper-service:8001` (dentro de la red Docker) · `http://localhost:8001` (en desarrollo local).

Documentación interactiva autogenerada por FastAPI: `/docs` (Swagger UI) y `/redoc`.

---

## `GET /scrape`

Dispara el scraping de practicas.pe y Bumeran en paralelo, deduplica por id y devuelve la lista consolidada.

| Campo | Valor |
| --- | --- |
| **Método** | `GET` |
| **Path** | `/scrape` |
| **Auth** | No |
| **Query params** | `fuente` (opcional, repetible): `practicas_pe` \| `bumeran`. Sin valor = todas |
| **Request body** | — |
| **Content-Type respuesta** | `application/json` |

### Response 200 — `OfertaIn[]`

```json
[
  {
    "id": "a3f91b7c2e8d1f04b9c5",
    "titulo": "Practicante de Data Analytics",
    "empresa": "BCP",
    "fecha_publicacion": "2026-11-13T10:30:00+00:00",
    "url": "https://www.practicas.pe/oferta/12345",
    "descripcion": "",
    "fuente": "practicas_pe",
    "score": null
  }
]
```

| Campo | Tipo | Notas |
| --- | --- | --- |
| `id` | string(≤64) | Hash SHA1 del `url` (24 chars). Idempotencia aguas abajo. |
| `titulo` | string(1-512) | — |
| `empresa` | string(1-256) | — |
| `fecha_publicacion` | datetime | ISO-8601 con zona |
| `url` | string | Debe comenzar con `http://` o `https://` |
| `descripcion` | string(≤10 000) | Puede quedar vacío si el listado no lo trae |
| `fuente` | enum | `"practicas_pe"` \| `"bumeran"` |
| `score` | float\|null | Siempre `null` aquí; lo asigna filter-service |

### Fuentes caídas

La caída de un portal **nunca** convierte la respuesta en error: el aggregate `ScrapeResult` la registra y se devuelve 200 con lo que sí se obtuvo (lista vacía si cayeron todas). Las fuentes que fallaron viajan en el header `X-Fuentes-Fallidas: bumeran` para no romper el contrato del body (`OfertaIn[]`).

### Response 422 — fuente no configurada

```json
{ "error": "fuente: ninguna fuente configurada coincide" }
```

---

## `GET /health`

Health check simple. No valida las páginas remotas — solo responde que el proceso está arriba. Lo usa Docker Compose y n8n.

| Campo | Valor |
| --- | --- |
| **Método** | `GET` |
| **Path** | `/health` |

### Response 200

```json
{ "service": "scraper-service", "status": "ok" }
```

---

## Errores comunes

| HTTP | Causa típica |
| --- | --- |
| `422` | `fuente` no corresponde a ninguna fuente configurada |
| `504` (timeout del proxy) | Toda la ronda de scraping superó el timeout global del gateway (si hay uno delante) |
