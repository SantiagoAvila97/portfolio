# Backend

Mapa de contenido de la fase. Organiza las clases y prácticas del backend de Gestión Empresarial según el recorrido que va del diseño de una API a la verificación de su persistencia.

## Diseñar la API

- [[Arquitectura Backend]] · Responsabilidades de controller, service, repository y middleware, y cuándo separar esas capas.
- [[HTTP]] · Métodos, estructura de los mensajes y significado de los códigos de respuesta.
- **REST y OpenAPI** · Recursos, parámetros y contrato consumible por clientes y Swagger UI.

## Ejecutar y verificar el servicio

- **Monorepo** · Cómo se ubica el backend en Portfolio y cómo se relacionan la estructura del repositorio y los despliegues.
- [[Python]] · Empaquetado, dependencias, intérprete de `.venv` y el diagnóstico de `ModuleNotFoundError`.
- **FastAPI** · Recorrido de una petición desde Uvicorn hasta el endpoint y composición de rutas con `APIRouter`.
- **Testing** · Pruebas del contrato HTTP y diferencia entre la salud de la API y una consulta a PostgreSQL.

## Conectar PostgreSQL

- **Supabase** · Modos de conexión, SSL y configuración local mediante `DATABASE_URL`.
- **SQLAlchemy** · `Engine`, ciclo de la conexión y comprobación con `SELECT 1`.
- **Psycopg** · Rol del driver en la comunicación con PostgreSQL.

## Clase 05 · Catálogo de cargos

Sigue el recorrido desde FastAPI hacia Pydantic y el Schema de respuesta, o desde el Repository hacia SQLAlchemy y el Model de persistencia. La inyección de dependencias une el ciclo de vida de la aplicación con la sesión de cada petición.

Para la práctica CRUD, parte de Arquitectura Backend y sigue Service → Repository → SQLAlchemy → Transacciones. Desde FastAPI, Configuración de entorno explica cuándo se habilitan las escrituras. REST y OpenAPI reúne las operaciones del catálogo y el significado de desactivar un cargo.

## Flujo de ejecución en Portfolio

```mermaid
flowchart TD
    subgraph HTTP["Petición HTTP"]
        Client["Cliente"] --> Uvicorn["Uvicorn"]
        Uvicorn --> App["FastAPI"]
        App --> Router["APIRouter: prefijo /api"]
        Router --> Health["GET /api/health"]
        Health --> Response["HTTP 200 con status ok"]
        Router --> Catalog["GET /api/cargos"]
        Catalog --> Session["Depends(get_session): sesión de la petición"]
        Session --> Repo["Repository: list_cargos(session)"]
        Repo --> ORM["SQLAlchemy: SELECT Cargo ORDER BY id"]
        ORM --> PgDriver["Psycopg"]
        PgDriver --> CargoTable["Supabase: gestion_empresarial.cargos"]
        CargoTable -->|filas devueltas por Psycopg| Results["SQLAlchemy: objetos Cargo"]
        Results --> Contract["FastAPI y Pydantic: CargoResponse"]
        Contract --> CatalogOK["HTTP 200 con lista JSON"]
        Session -->|fábrica ausente| CatalogError["HTTP 503"]
        ORM -->|error de acceso capturado por la ruta| CatalogError
    end
    subgraph DB["Comprobación de PostgreSQL desde la terminal"]
        CLI["python -m gestion_empresarial_api.database"] --> Config["Leer DATABASE_URL"]
        Config --> Engine["SQLAlchemy Engine"]
        Engine --> Driver["Psycopg"]
        Driver -->|SELECT 1| Postgres["PostgreSQL en Supabase"]
        Postgres -->|devuelve 1| Success["Conexión comprobada; código 0"]
    end
```

`/api/health` responde sin consultar PostgreSQL. El comando `SELECT 1` comprueba la conexión. `/api/cargos` además depende de que exista la tabla y de que el rol del backend pueda leerla. La sesión de la petición se cierra al finalizar.

[Rutas del catálogo](https://github.com/SantiagoAvila97/portfolio/blob/b9dabfe482f16bd1011a5461ec6858ae215ea0cb/projects/gestion-empresarial/backend/src/gestion_empresarial_api/api/routes/cargos.py) · [Service](https://github.com/SantiagoAvila97/portfolio/blob/b9dabfe482f16bd1011a5461ec6858ae215ea0cb/projects/gestion-empresarial/backend/src/gestion_empresarial_api/services/cargos.py) · [Repositorio](https://github.com/SantiagoAvila97/portfolio/blob/b9dabfe482f16bd1011a5461ec6858ae215ea0cb/projects/gestion-empresarial/backend/src/gestion_empresarial_api/repositories/cargos.py)
