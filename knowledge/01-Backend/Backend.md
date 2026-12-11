# Backend

Mapa de contenido de la fase. Organiza las clases y prácticas del backend de Gestión Empresarial según el recorrido que va del diseño de una API a la verificación de su persistencia.

**Estado.** Fase 01 — Backend esencial completada. La siguiente fase es Frontend Architecture.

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

Para la práctica CRUD, parte de Arquitectura Backend. Service explica las transacciones y conduce a Repository, que usa SQLAlchemy. Desde FastAPI, Configuración de entorno explica cuándo se habilitan las escrituras. REST y OpenAPI reúne las operaciones del catálogo y el significado de desactivar un cargo.

## Flujo de ejecución en Portfolio

El ciclo de vida de la petición está en la nota HTTP. El arranque de la aplicación está en FastAPI y el diagnóstico de errores, en Testing. El recorrido de salud y `SELECT 1` está en Testing. El catálogo pasa además por los controles de acceso y las consultas a PostgreSQL.

## Clase 06 · Seguridad esencial

Seguridad reúne identidad y permisos. Desde FastAPI puedes recorrer las dependencias de seguridad; desde HTTP, los middlewares y el preflight. El futuro frontend Angular consumirá este contrato, pero aún no forma parte del sistema.

[Rutas del catálogo](https://github.com/SantiagoAvila97/portfolio/blob/e8920501d8c84a8f29b127c6f8e048a29e1b8f50/projects/gestion-empresarial/backend/src/gestion_empresarial_api/api/routes/cargos.py) · [Pruebas de autorización](https://github.com/SantiagoAvila97/portfolio/blob/e8920501d8c84a8f29b127c6f8e048a29e1b8f50/projects/gestion-empresarial/backend/tests/test_auth.py)
