# Arquitectura Backend

## Patrón estudiado

```mermaid
flowchart LR
    C["Controller"] --> S["Service"]
    S --> R["Repository"]
    R --> DB["Base de datos"]
```

| Pieza | Responsabilidad |
| --- | --- |
| Controller | Traduce HTTP a una llamada de aplicación y devuelve una respuesta HTTP. |
| Service | Coordina el caso de uso y aplica reglas de negocio. |
| Repository | Encapsula la lectura y escritura de datos para los casos de uso. |
| Base de datos | Persiste datos y aplica las restricciones definidas en el esquema. |

El middleware envuelve la atención de la petición y puede aplicar políticas transversales, como registrar latencia. Un controller de ASP.NET Core y un endpoint de FastAPI pueden desempeñar la misma función de entrada HTTP. Las reglas de negocio pertenecen al caso de uso.

## Implementado en Portfolio

La aplicación registra un router de API y delega la ruta de salud a un módulo dedicado. `get_health` devuelve un resultado fijo y vive en la capa HTTP. La comprobación básica de conexión se ejecuta aparte. El listado llama a `list_cargos` en el repositorio. La consulta por ID, el alta y la edición pasan por el Service, que coordina la búsqueda, las reglas de actualización y las transacciones de escritura.

## Arquitectura general de Gestión Empresarial

```mermaid
flowchart TD
    Swagger["Cliente actual: Swagger UI"]
    Angular["Frontend Angular: pendiente"]
    Swagger --> HTTP["Uvicorn / ASGI"]
    Angular -.->|integración futura| HTTP
    HTTP --> API["FastAPI"]
    API --> MW["Middlewares: CORS y controles locales"]
    MW --> Router["Routers HTTP"]
    Router --> Checks["Seguridad: identidad y roles"]
    Checks -->|verifica Bearer| Auth["Supabase Auth"]
    Checks -->|consulta roles| ORM["SQLAlchemy"]
    Router --> Contract["Schemas Pydantic"]
    Router -->|detalle y escrituras| Service["Services"]
    Router -->|listado| Repo["Repositories"]
    Service --> Repo
    Repo --> Model["Models ORM"]
    Repo --> ORM
    ORM --> Driver["Psycopg"]
    Driver --> DB["Supabase PostgreSQL"]
    classDef http fill:#dbeafe,stroke:#2563eb,color:#172554
    classDef app fill:#ccfbf1,stroke:#0f766e,color:#134e4a
    classDef security fill:#fce7f3,stroke:#be185d,color:#500724
    classDef domain fill:#fef3c7,stroke:#b45309,color:#451a03
    classDef data fill:#ede9fe,stroke:#7c3aed,color:#2e1065
    class Swagger,Angular,HTTP http
    class API,MW,Router,Contract app
    class Checks,Auth security
    class Service domain
    class Repo,Model,ORM,Driver,DB data
```

Los enlaces del diagrama indican llamadas o dependencias. Supabase Auth verifica la identidad por HTTP; PostgreSQL se alcanza por el driver y conserva roles y cargos. La validación del contrato vive en el límite de la API. El orden de ejecución se detalla en «Ciclo de vida de una petición HTTP», en la nota HTTP.

[Composición de la aplicación](https://github.com/SantiagoAvila97/portfolio/blob/e8920501d8c84a8f29b127c6f8e048a29e1b8f50/projects/gestion-empresarial/backend/src/gestion_empresarial_api/main.py) · [Dependencias de seguridad](https://github.com/SantiagoAvila97/portfolio/blob/e8920501d8c84a8f29b127c6f8e048a29e1b8f50/projects/gestion-empresarial/backend/src/gestion_empresarial_api/api/dependencies.py) · [Persistencia](https://github.com/SantiagoAvila97/portfolio/blob/e8920501d8c84a8f29b127c6f8e048a29e1b8f50/projects/gestion-empresarial/backend/src/gestion_empresarial_api/repositories/cargos.py)

[Composición del router](https://github.com/SantiagoAvila97/portfolio/blob/972f40b53dcda2e83f2c6c57c8b4ab8ceb0d63d7/projects/gestion-empresarial/backend/src/gestion_empresarial_api/api/router.py) · [Endpoint de salud](https://github.com/SantiagoAvila97/portfolio/blob/972f40b53dcda2e83f2c6c57c8b4ab8ceb0d63d7/projects/gestion-empresarial/backend/src/gestion_empresarial_api/api/routes/health.py)

Relacionado: [[Monorepo]]

## Recorrido de repaso

- Ubica los límites entre HTTP, seguridad, negocio y persistencia. Sigue en HTTP la ida, los rechazos y el retorno de la respuesta.
- Revisa en FastAPI qué se prepara al arrancar, qué pertenece a cada petición y qué se libera al apagar.
- Compara qué negocia el preflight de CORS, quién emite y verifica el token y cómo RBAC decide qué puede hacer el usuario autenticado.
- En transacciones, compara un alta confirmada con un conflicto por un nombre duplicado. Usa el diagnóstico de Testing para elegir la primera comprobación según el síntoma.
