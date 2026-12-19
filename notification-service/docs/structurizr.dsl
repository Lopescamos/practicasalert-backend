workspace "notification-service" "C3 de notification-service: digest por Telegram. Stateless. Separa qué se envía (composer) de cómo se transporta (TelegramNotifier)." {

    model {
        n8n = softwareSystem "n8n Orchestrator" "POST /notify con las ofertas nuevas" "ExternalSystem"
        frontend = softwareSystem "Web App (offers-mfe)" "Reenvío manual de una oferta" "ExternalSystem"
        telegram = softwareSystem "Telegram Bot API" "sendMessage" "ExternalSystem"
        storageService = softwareSystem "storage-service" "POST /ofertas/{id}/notificada" "ExternalSystem"

        practicasAlert = softwareSystem "PracticasAlert" "Pipeline ETL de ofertas de prácticas" {
            svc = container "notification-service" "Último paso del ETL: avisa al candidato por Telegram" "FastAPI / Python 3.12 (DDD)" {
                group "interfaces" {
                    notifyController = component "NotifyController" "POST /notify" "FastAPI Router" "Controller"
                    healthController = component "HealthController" "GET /health" "FastAPI Router" "Controller"
                    resources = component "NotifyRequestResource, NotifyResponseResource" "Con transform assemblers" "Pydantic v2" "Resource"
                }
                group "commands" {
                    notifyCommand = component "NotifyOfertasCommand" "Ofertas a incluir en el digest" "dataclass" "Command"
                }
                group "application services" {
                    notificationService = component "NotificationCommandService" "Prepara el digest, lo envía y marca cada oferta en storage (best-effort)" "Python Class" "Service"
                    composer = component "DigestMessageComposer" "Qué se envía: Markdown con top 10 + 'y N más'" "Python Class" "Service"
                    notifierPort = component "Notifier (port)" "is_configured, send" "Protocol" "Port"
                    statusPort = component "OfertaStatusService (port)" "mark_notified" "Protocol" "Port"
                    eventLogger = component "DomainEventLogger" "Publica DigestSentEvent como log JSON" "Python Class" "Service"
                }
                group "domain" {
                    digest = component "NotificationDigest (aggregate)" "prepare, visibles, restantes, mark_sent" "dataclass" "Aggregate"
                    ofertaNotificable = component "OfertaNotificable (entity)" "id, titulo, empresa, url, score" "frozen dataclass" "Aggregate"
                    valueObjects = component "Value objects" "Score, Fuente, NotificationReceipt" "frozen dataclass / Enum" "ValueObject"
                    events = component "DigestSentEvent" "Total y visibles enviados" "frozen dataclass" "DomainEvent"
                }
                group "infrastructure" {
                    telegramNotifier = component "TelegramNotifier" "Cómo se transporta: Bot API sendMessage (Markdown)" "httpx" "Adapter"
                    httpStatusService = component "HttpOfertaStatusService" "Cliente de storage-service" "httpx" "Adapter"
                }
            }
        }

        n8n -> notifyController "POST /notify" "HTTP / JSON"
        frontend -> notifyController "POST /notify" "HTTP / JSON"
        notifyController -> resources "Valida y transforma"
        notifyController -> notifyCommand "Construye"
        notifyController -> notificationService "Invoca"
        notificationService -> digest "prepare / mark_sent"
        notificationService -> composer "compose"
        notificationService -> notifierPort "send"
        notificationService -> statusPort "mark_notified"
        notificationService -> eventLogger "Despacha eventos"
        digest -> ofertaNotificable "Contiene"
        digest -> events "Registra"
        digest -> valueObjects "Usa"
        telegramNotifier -> notifierPort "Implementa"
        httpStatusService -> statusPort "Implementa"
        telegramNotifier -> telegram "POST sendMessage" "HTTPS / JSON"
        httpStatusService -> storageService "POST /ofertas/{id}/notificada" "HTTP / JSON"
    }

    views {
        component svc "Componentes" {
            include *
            autolayout lr
            description "C3 de notification-service: interfaces → application → domain ← infrastructure (puertos y adaptadores)."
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
