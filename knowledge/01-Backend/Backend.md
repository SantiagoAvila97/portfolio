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

## Flujo de ejecución en Portfolio

```mermaid
flowchart TD
    subgraph HTTP["Petición HTTP"]
        Client["Cliente"] --> Uvicorn["Uvicorn"]
        Uvicorn --> App["FastAPI"]
        App --> Router["APIRouter: prefijo /api"]
        Router --> Health["GET /api/health"]
        Health --> Response["HTTP 200 con status ok"]
    end
    subgraph DB["Comprobación de PostgreSQL desde la terminal"]
        CLI["python -m gestion_empresarial_api.database"] --> Config["Leer DATABASE_URL"]
        Config --> Engine["SQLAlchemy Engine"]
        Engine --> Driver["Psycopg"]
        Driver -->|SELECT 1| Postgres["PostgreSQL en Supabase"]
        Postgres -->|devuelve 1| Success["Conexión comprobada; código 0"]
    end
```

Los recorridos son independientes. El endpoint de salud responde desde FastAPI y la consulta a PostgreSQL se ejecuta mediante el comando de terminal.
