# Progreso académico

| Clase | Evaluación | Estado |
| --- | --- | --- |
| 01 · Arquitectura Backend | 4/5 | Aprobada. Responsabilidades de controller, service, repository, middleware y persistencia. |
| 02 · HTTP | 5/6 | Aprobada. Métodos, estructura de mensajes y códigos de estado. |
| 03 · REST y OpenAPI | 6/6 | Aprobada. Recursos, operaciones, parámetros y contrato de API. |
| 04 · Python y FastAPI | 7/10 inicial | Aprobada a nivel conceptual básico, con refuerzos pendientes. |
| 05 · Conexión a Supabase | 3/5 | Conexión verificada. |
| 05 · Persistencia | 3/5 | Catálogo de lectura verificado. |
| 05 · Práctica CRUD | 6/6 | Verificaciones exitosas. |
| 05 · Evaluación final CRUD | 4/5 | Clase 05 finalizada. |
| 06 · Autenticación | 4/4 | Verificaciones funcionales confirmadas por el usuario. |
| 06 · Autorización RBAC | 10/10 | Verificaciones funcionales y automatizadas confirmadas por el usuario. |
| 06 · CORS | Sin nota funcional registrada | Implementación y pruebas automatizadas verificadas. Integración en navegador pendiente. |
| 06 · Evaluación final | Pendiente | Clase 06 en curso. |

## Prácticas realizadas

- Backend FastAPI con `GET /api/health`, documentación interactiva y esquema OpenAPI. Las tres pruebas iniciales cubren salud, Swagger UI y el contrato.
- Instalación editable del backend con Python 3.13.17 y recuperación de un `ModuleNotFoundError` al usar el intérprete de `.venv` e instalar el paquete y sus dependencias.
- **Clase 05 · Conexión.** Integración de SQLAlchemy y Psycopg mediante `DATABASE_URL`. El usuario confirmó que `SELECT 1` funciona.
- **Clase 05 · Persistencia.** Migración del catálogo aplicada en Supabase. El usuario confirmó que `GET /api/cargos` funciona.
- **Clase 05 · CRUD.** El usuario confirmó las seis verificaciones de la práctica y la ejecución exitosa de las pruebas automatizadas.
- **Clase 06 · Autenticación.** Confirmadas la identidad verificada, la consulta autenticada, el bloqueo sin token y el acceso público a salud.
- **Clase 06 · RBAC.** Confirmadas las diez verificaciones. Se identificó y corrigió una asignación invertida de roles entre los usuarios de prueba.
- **Clase 06 · CORS.** La suite del backend registró 99 pruebas exitosas tras integrar CORS. Se probaron orígenes, preflight, errores y exposición de `Location` con dependencias simuladas.

## Refuerzos y pendientes

- **Clase 04.** Explicar el recorrido desde `pyproject.toml` hasta la importación del paquete y el recorrido de una petición por FastAPI. Repasar `TestClient` y la diferencia entre monorepo y polyrepo.
- **Durante la integración frontend.** Reforzar la diferencia entre Model de persistencia y Schema de la API.
- **Clase 06.** Verificar la integración CORS en un navegador cuando exista el cliente Angular y completar la evaluación final.
