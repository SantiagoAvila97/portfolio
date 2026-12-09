# Progreso académico

| Clase | Evaluación | Estado |
| --- | --- | --- |
| 01 · Arquitectura Backend | 4/5 | Aprobada. Responsabilidades de controller, service, repository, middleware y persistencia. |
| 02 · HTTP | 5/6 | Aprobada. Métodos, estructura de mensajes y códigos de estado. |
| 03 · REST y OpenAPI | 6/6 | Aprobada. Recursos, operaciones, parámetros y contrato de API. |
| 04 · Python y FastAPI | 7/10 inicial | Aprobada a nivel conceptual básico, con refuerzos pendientes. |
| 05 · Conexión a Supabase | 3/5 | Conexión verificada. |
| 05 · Persistencia | 3/5 | Catálogo de lectura verificado. |

## Prácticas realizadas

- Backend FastAPI con `GET /api/health`, documentación interactiva y esquema OpenAPI. Las tres pruebas iniciales cubren salud, Swagger UI y el contrato.
- Instalación editable del backend con Python 3.13.17 y recuperación de un `ModuleNotFoundError` al usar el intérprete de `.venv` e instalar el paquete y sus dependencias.
- **Clase 05 · Conexión.** Integración de SQLAlchemy y Psycopg mediante `DATABASE_URL`. El usuario confirmó que `SELECT 1` funciona.
- **Clase 05 · Persistencia.** Migración del catálogo aplicada en Supabase. El usuario confirmó que `GET /api/cargos` funciona.

## Refuerzos y pendientes

- **Clase 04.** Explicar el recorrido desde `pyproject.toml` hasta la importación del paquete y el recorrido de una petición por FastAPI. Repasar `TestClient` y la diferencia entre monorepo y polyrepo.
- **Clase 05.** Reforzar Model frente a Schema y la inyección de dependencias con `Depends(get_session)`.
- **Implementación pendiente.** Incorporar operaciones de escritura al catálogo.
- **Pruebas automatizadas.** Ejecución pendiente de confirmación por parte del usuario.
