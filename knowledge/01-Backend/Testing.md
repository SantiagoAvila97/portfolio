# Testing

`TestClient(app)` llama a la aplicación dentro del proceso de prueba, sin levantar Uvicorn en un puerto. Estas son las tres pruebas iniciales de pytest:

| Prueba | Evidencia |
| --- | --- |
| `test_health_returns_ok` | `GET /api/health` responde con `200` y el JSON exacto `{"status":"ok"}`. |
| `test_swagger_ui_is_available` | `GET /docs` devuelve HTML e incluye referencias a Swagger UI y al esquema. |
| `test_openapi_documents_health` | `GET /openapi.json` documenta una respuesta JSON `200` para la ruta de salud. |

Desde el backend, con el extra `dev` instalado, ejecuta `python -m pytest` usando el intérprete de `.venv`.

## Salud HTTP y comprobación de PostgreSQL

```mermaid
flowchart LR
    C["Cliente HTTP"] --> H["GET /api/health"]
    H --> O["200 si la API atiende la solicitud"]
    T["Comando local de base de datos"] --> Q["SELECT 1 vía SQLAlchemy y Psycopg"]
    Q --> D["Resultado 1 si PostgreSQL ejecuta la consulta"]
```

En Portfolio los dos recorridos son independientes. Si se pierde la conexión a PostgreSQL, el endpoint de salud puede seguir devolviendo `200`. Un `SELECT 1` exitoso confirma que una conexión pudo ejecutar una consulta y devolver un resultado en ese momento. Para validar una tabla y el acceso del backend hace falta probar también el catálogo con PostgreSQL real.

Para comprobar PostgreSQL, ejecuta `python -m gestion_empresarial_api.database` desde el backend con `.venv` activo y la configuración descrita en la nota Supabase.

## Pruebas del catálogo

El repositorio incluye pruebas del contrato JSON y OpenAPI, del catálogo vacío, del manejo de `503` y del cierre de la sesión. Las pruebas HTTP del catálogo sustituyen la sesión o la configuración y no necesitan Supabase. Existe además una comprobación del DDL que SQLAlchemy genera para el modelo PostgreSQL.

La suite de CRUD también cubre alta con `Location`, edición parcial, desactivación y reactivación, validación `422`, conflictos `409` y rollback cuando falla la confirmación. Verifica que el mismo OpenAPI muestre u oculte las escrituras según el entorno. La prueba de conflicto simula el diagnóstico de PostgreSQL. Una prueba con sesiones sustituidas no mide concurrencia ni bloqueos reales de la base.

[Pruebas de operaciones CRUD](https://github.com/SantiagoAvila97/portfolio/blob/b9dabfe482f16bd1011a5461ec6858ae215ea0cb/projects/gestion-empresarial/backend/tests/test_cargo_operations.py)

## Pruebas de seguridad

La suite simula Supabase Auth y PostgreSQL para comprobar identidad, matriz RBAC, separación de sesiones y preflight. Verifica también que un origen autorizado pueda leer `401` y `403` y que `Location` se exponga en el alta. Estas pruebas de contrato no sustituyen la futura validación en un navegador con Angular.

[Pruebas de Auth y RBAC](https://github.com/SantiagoAvila97/portfolio/blob/e8920501d8c84a8f29b127c6f8e048a29e1b8f50/projects/gestion-empresarial/backend/tests/test_auth.py) · [Pruebas de CORS](https://github.com/SantiagoAvila97/portfolio/blob/e8920501d8c84a8f29b127c6f8e048a29e1b8f50/projects/gestion-empresarial/backend/tests/test_cors.py)

[Pruebas del catálogo](https://github.com/SantiagoAvila97/portfolio/blob/cfd6da466a0640e876c0f5b2b3bdd822b70df512/projects/gestion-empresarial/backend/tests/test_cargos.py)

[Pruebas existentes](https://github.com/SantiagoAvila97/portfolio/blob/972f40b53dcda2e83f2c6c57c8b4ab8ceb0d63d7/projects/gestion-empresarial/backend/tests/test_health.py) · [Comprobación de PostgreSQL](https://github.com/SantiagoAvila97/portfolio/blob/972f40b53dcda2e83f2c6c57c8b4ab8ceb0d63d7/projects/gestion-empresarial/backend/src/gestion_empresarial_api/database.py)
