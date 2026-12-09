# Progreso académico

| Clase | Evaluación | Estado |
| --- | --- | --- |
| 01 · Arquitectura Backend | 4/5 | Aprobada. Responsabilidades de controller, service, repository, middleware y persistencia. |
| 02 · HTTP | 5/6 | Aprobada. Métodos, estructura de mensajes y códigos de estado. |
| 03 · REST y OpenAPI | 6/6 | Aprobada. Recursos, operaciones, parámetros y contrato de API. |
| 04 · Python y FastAPI | 7/10 inicial | Aprobada a nivel conceptual básico, con refuerzos pendientes. |
| 05 · Supabase y persistencia | 3/5 inicial | En curso. |

## Prácticas realizadas

- Backend FastAPI con `GET /api/health`, documentación interactiva y esquema OpenAPI. Tres pruebas existentes cubren salud, Swagger UI y el contrato.
- Instalación editable del backend con Python 3.13.17 y recuperación de un `ModuleNotFoundError` al usar el intérprete de `.venv` e instalar el paquete y sus dependencias.
- Integración de SQLAlchemy y Psycopg mediante `DATABASE_URL`. Comprobación real de conexión con `SELECT 1` completada con éxito, según el registro de la práctica.

## Refuerzos y pendientes

- **Clase 04.** Explicar el recorrido desde `pyproject.toml` hasta la importación del paquete y el recorrido de una petición por FastAPI. Repasar `TestClient` y la diferencia entre monorepo y polyrepo.
- **Clase 05.** Explicar qué evidencia aporta `SELECT 1` y por qué `GET /api/health` puede responder aunque PostgreSQL esté inaccesible.
- **Implementación pendiente.** Crear el catálogo de cargos laborales y sus endpoints.
