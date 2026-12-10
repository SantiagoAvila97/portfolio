# Ciclo de vida de una petición HTTP

Una petición atraviesa límites distintos. El navegador o Swagger envía HTTP. Uvicorn entrega el evento ASGI a FastAPI. El router encuentra la operación y el manejador coordina el resultado según el caso de uso.

## Ida y salida anticipada

```mermaid
flowchart TD
    Client["Cliente: solicitud HTTP"] --> ASGI["Uvicorn / ASGI"]
    ASGI --> MW["Middlewares: CORS y controles locales"]
    MW --> Router["Router: método y ruta"]
    Router --> Inputs["FastAPI resuelve dependencias de seguridad y valida la entrada"]
    Inputs --> Handler["Endpoint de cargos"]
    Handler --> Service["Service: detalle o escritura"]
    Handler -->|listado| Repo["Repository"]
    Service --> Repo
    Repo --> ORM["SQLAlchemy: Session y Engine"]
    ORM --> Driver["Psycopg"]
    Driver --> DB["PostgreSQL"]
    Inputs -->|sin identidad válida| AuthError["401"]
    Inputs -->|rol insuficiente| RoleError["403"]
    Inputs -->|entrada inválida| InputError["422"]
    Service -->|cargo inexistente| Missing["404"]
    Service -->|UNIQUE de nombre| Duplicate["409"]
    Inputs -->|Auth o consulta de roles indisponible| Unavailable["503"]
    ORM -->|fallo de acceso a datos capturado| Unavailable
    classDef http fill:#dbeafe,stroke:#2563eb,color:#172554
    classDef app fill:#ccfbf1,stroke:#0f766e,color:#134e4a
    classDef security fill:#fce7f3,stroke:#be185d,color:#500724
    classDef domain fill:#fef3c7,stroke:#b45309,color:#451a03
    classDef data fill:#ede9fe,stroke:#7c3aed,color:#2e1065
    class Client,ASGI http
    class MW,AuthError,RoleError security
    class Router,Inputs,Handler app
    class Service domain
    class Repo,ORM,Driver,DB data
```

El bloque de dependencias y validación indica trabajo previo al manejador. No es una regla universal sobre el orden de todas las validaciones de Pydantic con respecto a todas las dependencias. El preflight CORS se resuelve antes del router; el control local también puede rechazar una solicitud efectiva antes de las dependencias.

## Retorno

```mermaid
flowchart LR
    DB["PostgreSQL"] --> Result["Resultado de persistencia vía Psycopg"]
    Result --> Value["Model Cargo o resultado del Service"]
    Value --> DTO["Schema CargoResponse"]
    DTO --> JSON["FastAPI: serialización JSON"]
    JSON --> Response["Respuesta HTTP y headers"]
    Response --> Client["Cliente"]
```

- **Listado.** La ruta llama directamente al repositorio y FastAPI serializa una lista. Una colección vacía devuelve `200` con `[]`.
- **Detalle.** El service busca por ID y traduce la ausencia a “cargo no encontrado”, que la ruta convierte en `404`.
- **Escritura.** El service usa una transacción propia. Prepara la respuesta dentro del bloque y devuelve éxito después del commit. El alta incluye `Location`.
- **Salud.** `GET /api/health` responde sin consultar Auth, roles ni la tabla de cargos. `GET /api/auth/me` verifica identidad y roles sin pasar por el service de cargos.

[[Arquitectura Backend|Volver a la arquitectura]] · [[Diagnóstico de errores|Seguir el diagnóstico]]

[Rutas y errores de cargos](https://github.com/SantiagoAvila97/portfolio/blob/e8920501d8c84a8f29b127c6f8e048a29e1b8f50/projects/gestion-empresarial/backend/src/gestion_empresarial_api/api/routes/cargos.py) · [Dependencias](https://github.com/SantiagoAvila97/portfolio/blob/e8920501d8c84a8f29b127c6f8e048a29e1b8f50/projects/gestion-empresarial/backend/src/gestion_empresarial_api/api/dependencies.py) · [Service de cargos](https://github.com/SantiagoAvila97/portfolio/blob/e8920501d8c84a8f29b127c6f8e048a29e1b8f50/projects/gestion-empresarial/backend/src/gestion_empresarial_api/services/cargos.py)
