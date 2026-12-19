workspace "filter-service" "C3 de filter-service: scoring por keywords. Stateless. Aggregate FilterCriteria con la regla de relevancia." {

    model {
        n8n = softwareSystem "n8n Orchestrator" "POST /filter con el resultado del scrape" "ExternalSystem"
        frontend = softwareSystem "Web App (filtering-mfe)" "Muestra el criterio vigente" "ExternalSystem"

        practicasAlert = softwareSystem "PracticasAlert" "Pipeline ETL de ofertas de prácticas" {
            svc = container "filter-service" "Puntúa y filtra ofertas contra el perfil técnico" "FastAPI / Python 3.12 (DDD)" {
                group "interfaces" {
                    filterController = component "FilterController" "POST /filter, GET /config" "FastAPI Router" "Controller"
                    healthController = component "HealthController" "GET /health" "FastAPI Router" "Controller"
                    resources = component "FilterRequestResource, FilterConfigResource, OfertaInResource" "Con transform assemblers" "Pydantic v2" "Resource"
                }
                group "commands" {
                    filterCommand = component "FilterOfertasCommand" "Ofertas + overrides opcionales de keywords/min_score" "dataclass" "Command"
                }
                group "queries" {
                    criteriaQuery = component "GetFilterCriteriaQuery" "Criterio vigente" "dataclass" "Query"
                }
                group "application services" {
                    filterService = component "FilterCommandService" "Aplica el criterio (o su override) a las ofertas" "Python Class" "Service"
                    criteriaQueryService = component "FilterCriteriaQueryService" "Devuelve el criterio vigente" "Python Class" "Service"
                }
                group "domain" {
                    filterCriteria = component "FilterCriteria (aggregate)" "score = hits / total keywords; relevante si score >= min_score; orden desc" "frozen dataclass" "Aggregate"
                    ofertaCandidata = component "OfertaCandidata (entity)" "searchable_text, with_score" "frozen dataclass" "Aggregate"
                    valueObjects = component "Value objects" "Keyword, Score, Fuente" "frozen dataclass / Enum" "ValueObject"
                    criteriaRepositoryPort = component "FilterCriteriaRepository (port)" "get_current()" "Protocol" "Port"
                }
                group "infrastructure" {
                    settingsRepository = component "SettingsFilterCriteriaRepository" "Lee FILTER_KEYWORDS (CSV) y FILTER_MIN_SCORE" "pydantic-settings" "Repository"
                }
            }
        }

        n8n -> filterController "POST /filter" "HTTP / JSON"
        frontend -> filterController "GET /config" "HTTP / JSON"
        filterController -> resources "Valida y transforma"
        filterController -> filterCommand "Construye"
        filterController -> criteriaQuery "Construye"
        filterController -> filterService "Invoca"
        filterController -> criteriaQueryService "Invoca"
        filterService -> criteriaRepositoryPort "get_current"
        filterService -> filterCriteria "override / apply"
        criteriaQueryService -> criteriaRepositoryPort "get_current"
        filterCriteria -> ofertaCandidata "Puntúa"
        filterCriteria -> valueObjects "Usa"
        settingsRepository -> criteriaRepositoryPort "Implementa"
    }

    views {
        component svc "Componentes" {
            include *
            autolayout lr
            description "C3 de filter-service: interfaces → application → domain ← infrastructure (puertos y adaptadores)."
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
