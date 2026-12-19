workspace "storage-service" "C3 de storage-service: único microservicio con base de datos. DDD con command/query services, aggregates Oferta y PipelineRun y repositorios SQLAlchemy async." {

    model {
        n8n = softwareSystem "n8n Orchestrator" "Llama a /check, /save y /runs" "ExternalSystem"
        notificationService = softwareSystem "notification-service" "Marca ofertas como notificadas" "ExternalSystem"
        frontend = softwareSystem "Web App (Microfrontends)" "dashboard-mfe, offers-mfe y pipeline-mfe consumen /ofertas, /runs y /kpis" "ExternalSystem"
        postgres = softwareSystem "PostgreSQL 16" "Tablas ofertas y pipeline_runs" "Database"

        practicasAlert = softwareSystem "PracticasAlert" "Pipeline ETL de ofertas de prácticas" {
            svc = container "storage-service" "Único guardián del estado: idempotencia, ofertas, ejecuciones y KPIs" "FastAPI / Python 3.12 (DDD)" {
                group "interfaces" {
                    ofertasController = component "OfertasController" "POST /check, POST /save, GET /ofertas, POST /ofertas/{id}/notificada" "FastAPI Router" "Controller"
                    runsController = component "RunsController" "POST /runs, GET /runs" "FastAPI Router" "Controller"
                    kpisController = component "KpisController" "GET /kpis" "FastAPI Router" "Controller"
                    healthController = component "HealthController" "GET /health con SELECT 1" "FastAPI Router" "Controller"
                    resources = component "Resources + Transform assemblers" "OfertaInResource, OfertaResource, PipelineRunResource, DashboardKpisResource y sus assemblers" "Pydantic v2" "Resource"
                }
                group "commands" {
                    registerOfertasCommand = component "RegisterOfertasCommand" "Lote de ofertas filtradas a persistir" "dataclass" "Command"
                    markNotifiedCommand = component "MarkOfertaNotifiedCommand" "Marca una oferta como notificada" "dataclass" "Command"
                    registerRunCommand = component "RegisterPipelineRunCommand" "Métricas de una ejecución" "dataclass" "Command"
                }
                group "queries" {
                    checkQuery = component "CheckExistingOfertasQuery" "Ids a separar en nuevos/existentes" "dataclass" "Query"
                    listOfertasQuery = component "ListOfertasQuery" "Filtros: fuente, min_score, solo_notificadas, search, limit" "dataclass" "Query"
                    listRunsQuery = component "ListPipelineRunsQuery" "Últimas ejecuciones" "dataclass" "Query"
                    kpisQuery = component "GetDashboardKpisQuery" "KPIs operativos" "dataclass" "Query"
                }
                group "application services" {
                    ofertaCommandService = component "OfertaCommandService" "register_new (idempotente) y mark_notified. @transactional, devuelve Result" "Python Class" "Service"
                    runCommandService = component "PipelineRunCommandService" "Registra ejecuciones (upsert)" "Python Class" "Service"
                    ofertaQueryService = component "OfertaQueryService" "check_existing, list" "Python Class" "Service"
                    runQueryService = component "PipelineRunQueryService" "list" "Python Class" "Service"
                    dashboardQueryService = component "DashboardQueryService" "Calcula total, nuevas hoy, tasa, latencia, score promedio y semáforo" "Python Class" "Service"
                    eventLogger = component "DomainEventLogger" "Event handler: publica eventos de dominio como logs JSON" "Python Class" "Service"
                }
                group "domain" {
                    oferta = component "Oferta (aggregate)" "register, mark_as_notified, latency_hours" "dataclass" "Aggregate"
                    pipelineRun = component "PipelineRun (aggregate)" "Invariantes de conteos, filtering_rate, is_older_than" "dataclass" "Aggregate"
                    valueObjects = component "Value objects" "OfertaId, OfertaUrl, Score, Fuente, EstadoRun, EstadoPipeline, DashboardKpis" "frozen dataclass / Enum" "ValueObject"
                    events = component "Domain events" "OfertaRegisteredEvent, OfertaNotifiedEvent, PipelineRunRegisteredEvent" "frozen dataclass" "DomainEvent"
                    healthPolicy = component "PipelineHealthPolicy" "Semáforo ok / warning / error" "Domain Service" "Service"
                    ofertaRepositoryPort = component "OfertaRepository (port)" "Interfaz de persistencia de Oferta" "Protocol" "Port"
                    runRepositoryPort = component "PipelineRunRepository (port)" "Interfaz de persistencia de PipelineRun" "Protocol" "Port"
                }
                group "infrastructure" {
                    ofertaRepositoryImpl = component "OfertaRepositoryImpl" "INSERT ... ON CONFLICT DO NOTHING, filtros, agregados" "SQLAlchemy 2 async" "Repository"
                    runRepositoryImpl = component "PipelineRunRepositoryImpl" "merge por PK" "SQLAlchemy 2 async" "Repository"
                    persistenceAssemblers = component "Persistence entities + assemblers" "OfertaPersistenceEntity, PipelineRunPersistenceEntity y su mapeo al dominio" "SQLAlchemy Mapped[]" "Adapter"
                    migrations = component "Alembic migrations" "migrations/versions/YYYYMMDD_NNNN_*.py; corre al arrancar el contenedor" "Alembic" "Adapter"
                }
            }
        }

        n8n -> ofertasController "POST /check, POST /save" "HTTP / JSON"
        n8n -> runsController "POST /runs" "HTTP / JSON"
        notificationService -> ofertasController "POST /ofertas/{id}/notificada" "HTTP / JSON"
        frontend -> ofertasController "GET /ofertas" "HTTP / JSON"
        frontend -> runsController "GET /runs" "HTTP / JSON"
        frontend -> kpisController "GET /kpis" "HTTP / JSON"

        ofertasController -> resources "Valida y transforma"
        ofertasController -> registerOfertasCommand "Construye"
        ofertasController -> markNotifiedCommand "Construye"
        ofertasController -> checkQuery "Construye"
        ofertasController -> listOfertasQuery "Construye"
        ofertasController -> ofertaCommandService "Invoca"
        ofertasController -> ofertaQueryService "Invoca"
        runsController -> registerRunCommand "Construye"
        runsController -> listRunsQuery "Construye"
        runsController -> runCommandService "Invoca"
        runsController -> runQueryService "Invoca"
        kpisController -> kpisQuery "Construye"
        kpisController -> dashboardQueryService "Invoca"

        ofertaCommandService -> oferta "Oferta.register / mark_as_notified"
        ofertaCommandService -> ofertaRepositoryPort "find_existing_ids, add_all_new, save"
        ofertaQueryService -> ofertaRepositoryPort "find_existing_ids, list_by"
        runCommandService -> pipelineRun "PipelineRun.register"
        runCommandService -> runRepositoryPort "save"
        runQueryService -> runRepositoryPort "list_recent"
        dashboardQueryService -> ofertaRepositoryPort "count_all, count_detected_since, average_score"
        dashboardQueryService -> runRepositoryPort "find_last"
        dashboardQueryService -> healthPolicy "evaluate"
        oferta -> valueObjects "Usa"
        oferta -> events "Registra"
        pipelineRun -> events "Registra"

        ofertaRepositoryImpl -> ofertaRepositoryPort "Implementa"
        runRepositoryImpl -> runRepositoryPort "Implementa"
        ofertaRepositoryImpl -> persistenceAssemblers "Mapea"
        runRepositoryImpl -> persistenceAssemblers "Mapea"
        ofertaRepositoryImpl -> eventLogger "Despacha eventos vía EventDispatcher"
        ofertaRepositoryImpl -> postgres "Lee/escribe" "psycopg 3 async"
        runRepositoryImpl -> postgres "Lee/escribe" "psycopg 3 async"
        migrations -> postgres "DDL al arranque"
        healthController -> postgres "SELECT 1"
    }

    views {
        component svc "Componentes" {
            include *
            autolayout lr
            description "C3 de storage-service: interfaces → application → domain ← infrastructure (puertos y adaptadores)."
        }

        styles {
            element "Software System" {
                background #3E8ACC
                color #ffffff
            }
            element "Container" {
                background #438DD5
                color #ffffff
            }
            element "ExternalSystem" {
                background #999999
                color #ffffff
            }
            element "Controller" {
                shape RoundedBox
                background #1D75F0
                color #ffffff
            }
            element "Resource" {
                background #9CC3F5
                color #000000
            }
            element "Command" {
                shape Circle
                background #C22777
                color #ffffff
            }
            element "Query" {
                shape Ellipse
                background #42B8C2
                color #ffffff
            }
            element "Service" {
                background #6A4C93
                color #ffffff
            }
            element "Aggregate" {
                shape Hexagon
                background #F4B400
                color #000000
            }
            element "ValueObject" {
                background #F0EB0A
                color #000000
            }
            element "DomainEvent" {
                shape Ellipse
                background #FF9F43
                color #000000
            }
            element "Port" {
                shape Component
                background #C9A227
                color #000000
            }
            element "Repository" {
                shape Diamond
                background #F0EB0A
                color #000000
            }
            element "Adapter" {
                shape Component
                background #DDDDDD
                color #000000
            }
            element "Database" {
                shape Cylinder
                background #1E7C3A
                color #ffffff
            }
        }
    }
}
