# filter-service · Estado

## Estado actual

- **Versión**: 0.1.0
- **Rama estable**: `develop` (aún sin release en `main`)
- **Última modificación**: migración a DDD (domain / application / infrastructure / interfaces + kernel) con Poetry, siguiendo el patrón de FraudShield. Endpoints y contrato JSON sin cambios incompatibles.

### Qué está hecho

- [x] Aggregate `FilterCriteria` (keywords normalizadas y únicas, `relevance_of`, `apply`, `override`).
- [x] Entidad `OfertaCandidata`, VOs `Keyword`, `Score`, `Fuente`.
- [x] Puerto `FilterCriteriaRepository` con adaptador `SettingsFilterCriteriaRepository` (CSV en `FILTER_KEYWORDS`).
- [x] `POST /filter` (con overrides opcionales), `GET /config`, `GET /health`.
- [x] Tests: dominio y controller — 12 tests.

## Pendientes específicos

- [ ] Pesos por keyword (p. ej. `python` vale más que `docker`).
- [ ] Normalizar tildes al comparar (`automatización` vs `automatizacion`).
- [ ] Editar el criterio desde el filtering-mfe (requiere persistirlo; ver decisión pendiente).

## Decisiones pendientes

- **Persistencia del criterio**: guardarlo en storage-service (endpoint nuevo) o abrir una BD propia. El puerto `FilterCriteriaRepository` ya permite cambiar el adaptador sin tocar dominio ni application.

## Pendientes de documentación

- [ ] Ejemplos de cálculo de score en el one-pager.
