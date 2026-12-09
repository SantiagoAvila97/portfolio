# Testing

`pytest` ejecuta tres pruebas existentes. `TestClient(app)` llama a la aplicación dentro del proceso de prueba, sin levantar Uvicorn en un puerto.

| Prueba | Evidencia |
| --- | --- |
| `test_health_returns_ok` | `GET /api/health` responde con `200` y el JSON exacto `{"status":"ok"}`. |
| `test_swagger_ui_is_available` | `GET /docs` devuelve HTML e incluye referencias a Swagger UI y al esquema. |
| `test_openapi_documents_health` | `GET /openapi.json` documenta una respuesta JSON `200` para la ruta de salud. |

Desde el backend, con el extra `dev` instalado, ejecuta `python -m pytest` usando [[Python|el intérprete de .venv]].

## Salud HTTP y comprobación de PostgreSQL

```mermaid
flowchart LR
    C["Cliente HTTP"] --> H["GET /api/health"]
    H --> O["200 si la API atiende la solicitud"]
    T["Comando local de base de datos"] --> Q["SELECT 1 vía SQLAlchemy y Psycopg"]
    Q --> D["Resultado 1 si PostgreSQL ejecuta la consulta"]
```

En Portfolio los dos recorridos son independientes. Si se pierde la conexión a PostgreSQL, el endpoint de salud puede seguir devolviendo `200`. Un `SELECT 1` exitoso confirma que una conexión pudo ejecutar una consulta y devolver un resultado en ese momento. Para validar tablas, permisos de escritura o reglas de negocio hacen falta pruebas específicas.

Para comprobar PostgreSQL, ejecuta `python -m gestion_empresarial_api.database` desde el backend con `.venv` activo y la configuración descrita en [[Supabase]].

[Pruebas existentes](https://github.com/SantiagoAvila97/portfolio/blob/972f40b53dcda2e83f2c6c57c8b4ab8ceb0d63d7/projects/gestion-empresarial/backend/tests/test_health.py) · [Comprobación de PostgreSQL](https://github.com/SantiagoAvila97/portfolio/blob/972f40b53dcda2e83f2c6c57c8b4ab8ceb0d63d7/projects/gestion-empresarial/backend/src/gestion_empresarial_api/database.py)
