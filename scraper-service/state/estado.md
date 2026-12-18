# scraper-service · Estado

## Estado actual

- **Versión**: 0.1.0
- **Rama estable**: `develop` (aún sin release en `main`)
- **Última modificación**: migración a DDD (domain / application / infrastructure / interfaces + kernel) con Poetry, siguiendo el patrón de FraudShield. Endpoints y contrato JSON sin cambios incompatibles.

### Qué está hecho

- [x] Aggregate `ScrapeResult` (deduplicación por id, registro de fuentes caídas, `ScrapeCompletedEvent`).
- [x] Entidad `OfertaScrapeada.from_listing` que genera `OfertaId = sha1(url)[:24]` y normaliza título/empresa.
- [x] Puerto `OfertaSource` + DTO `RawListing`; adaptadores `PracticasPeSource` y `BumeranSource` sobre `HtmlListingSource`.
- [x] `GET /scrape` con filtro opcional `?fuente=` y header `X-Fuentes-Fallidas`; `GET /health`.
- [x] Tests: dominio, application con fuentes falsas, parsers HTML con respx y controller — 13 tests.

## Pendientes específicos

- [ ] Validar los selectores CSS contra el HTML real de practicas.pe y Bumeran y guardar fixtures reales en `tests/integration/sources/fixtures/`.
- [ ] Paginación (`?page=N`) con corte por fecha de publicación.
- [ ] Leer la fecha real de publicación de cada card (hoy se usa la hora del scrape si el portal no la expone).
- [ ] Seguir el link al detalle para traer la descripción completa.
- [ ] Delay / rate-limit entre requests.
- [ ] Tercer adaptador: computrabajo.com.pe (solo agrega una carpeta en `infrastructure/sources/`).

## Decisiones pendientes

- **Playwright vs httpx + BeautifulSoup** si los portales pasan a renderizar con JavaScript (imagen más pesada).
- **robots.txt**: consultar o no antes de cada ciclo.

## Pendientes de documentación

- [ ] Documentar cómo agregar una fuente nueva (adaptador + registro en `main.py`).
