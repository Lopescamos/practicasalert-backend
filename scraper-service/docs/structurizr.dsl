workspace "scraper-service" "C3 de scraper-service: extracción de practicas.pe y Bumeran. Stateless. Puertos OfertaSource con un adaptador HTML por portal." {

    model {
        n8n = softwareSystem "n8n Orchestrator" "Dispara GET /scrape en cada ciclo" "ExternalSystem"
        frontend = softwareSystem "Web App (pipeline-mfe)" "Disparo manual del scraping" "ExternalSystem"
        practicasPe = softwareSystem "practicas.pe" "Portal de prácticas (HTML público)" "ExternalSystem"
        bumeran = softwareSystem "Bumeran" "Bolsa de empleo (HTML público)" "ExternalSystem"

        practicasAlert = softwareSystem "PracticasAlert" "Pipeline ETL de ofertas de prácticas" {
            svc = container "scraper-service" "Primer paso del ETL: extrae y normaliza ofertas" "FastAPI / Python 3.12 (DDD)" {
                group "interfaces" {
                    scrapeController = component "ScrapeController" "GET /scrape?fuente= → OfertaIn[] + header X-Fuentes-Fallidas" "FastAPI Router" "Controller"
                    healthController = component "HealthController" "GET /health" "FastAPI Router" "Controller"
                    resources = component "OfertaInResource + assembler" "Contrato canónico OfertaIn (score = null)" "Pydantic v2" "Resource"
                }
                group "commands" {
                    runScrapeCommand = component "RunScrapeCommand" "Fuentes a consultar (vacío = todas)" "dataclass" "Command"
                }
                group "application services" {
                    scrapeService = component "ScrapeCommandService" "Consulta las fuentes en paralelo (asyncio.gather) y arma el ScrapeResult" "Python Class" "Service"
                    sourcePort = component "OfertaSource (port)" "fetch() -> RawListing[]" "Protocol" "Port"
                    eventLogger = component "DomainEventLogger" "Publica ScrapeCompletedEvent como log JSON" "Python Class" "Service"
                }
                group "domain" {
                    scrapeResult = component "ScrapeResult (aggregate)" "Deduplica por id y registra fuentes caídas" "dataclass" "Aggregate"
                    ofertaScrapeada = component "OfertaScrapeada (entity)" "from_listing: normaliza y genera OfertaId = sha1(url)[:24]" "frozen dataclass" "Aggregate"
                    valueObjects = component "Value objects" "OfertaId, OfertaUrl, Fuente" "frozen dataclass / Enum" "ValueObject"
                    events = component "ScrapeCompletedEvent" "Totales por fuente y fuentes fallidas" "frozen dataclass" "DomainEvent"
                }
                group "infrastructure" {
                    htmlSource = component "HtmlListingSource" "Base: descarga con httpx y parsea cards con selectores tolerantes" "httpx + BeautifulSoup + lxml" "Adapter"
                    practicasSource = component "PracticasPeSource" "Selectores de practicas.pe" "Python Class" "Adapter"
                    bumeranSource = component "BumeranSource" "Selectores de Bumeran" "Python Class" "Adapter"
                }
            }
        }

        n8n -> scrapeController "GET /scrape" "HTTP / JSON"
        frontend -> scrapeController "GET /scrape" "HTTP / JSON"
        scrapeController -> runScrapeCommand "Construye"
        scrapeController -> scrapeService "Invoca"
        scrapeController -> resources "Transforma"
        scrapeService -> sourcePort "fetch()"
        scrapeService -> scrapeResult "start / add_ofertas / record_failure / complete"
        scrapeService -> ofertaScrapeada "from_listing"
        scrapeService -> eventLogger "Despacha eventos"
        scrapeResult -> events "Registra"
        ofertaScrapeada -> valueObjects "Usa"
        practicasSource -> htmlSource "Hereda"
        bumeranSource -> htmlSource "Hereda"
        practicasSource -> sourcePort "Implementa"
        bumeranSource -> sourcePort "Implementa"
        practicasSource -> practicasPe "GET listado" "HTTPS / HTML"
        bumeranSource -> bumeran "GET listado" "HTTPS / HTML"
    }

    views {
        component svc "Componentes" {
            include *
            autolayout lr
            description "C3 de scraper-service: interfaces → application → domain ← infrastructure (puertos y adaptadores)."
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
