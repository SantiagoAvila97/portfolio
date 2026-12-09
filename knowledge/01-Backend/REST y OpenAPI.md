# REST y OpenAPI

Un recurso es una entidad o colección identificable. El endpoint combina un método y una ruta. CRUD describe operaciones sobre datos que suelen exponerse mediante métodos HTTP. Un segmento como `{id}` identifica un recurso en la ruta. Un parámetro de consulta como `?limit=20` modifica cómo se consulta la colección. Son ejemplos conceptuales. El catálogo de cargos sigue pendiente.

```mermaid
flowchart LR
    A["Rutas y tipos de FastAPI"] --> O["Contrato OpenAPI: /openapi.json"]
    O --> U["Swagger UI: /docs"]
    O --> C["Consumidores: equipos, clientes y herramientas"]
    U --> E["Probar GET /api/health"]
```

OpenAPI describe operaciones y esquemas en un documento procesable. Swagger UI renderiza ese documento y permite enviar peticiones de prueba. En Portfolio, las pruebas verifican por separado la página de Swagger y la presencia de la respuesta JSON de `GET /api/health` en el contrato.

[Pruebas de Swagger UI y OpenAPI](https://github.com/SantiagoAvila97/portfolio/blob/972f40b53dcda2e83f2c6c57c8b4ab8ceb0d63d7/projects/gestion-empresarial/backend/tests/test_health.py)
