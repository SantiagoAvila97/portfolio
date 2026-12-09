# REST y OpenAPI

Un recurso es una entidad o colección identificable. El endpoint combina un método y una ruta. CRUD describe operaciones sobre datos que suelen exponerse mediante métodos HTTP. Un segmento como `{id}` identifica un recurso en la ruta. Un parámetro de consulta como `?limit=20` modifica cómo se consulta la colección. Son ejemplos conceptuales. En Portfolio, `GET /api/cargos` publica la colección de solo lectura.

```mermaid
flowchart LR
    A["Rutas y tipos de FastAPI"] --> O["Contrato OpenAPI: /openapi.json"]
    O --> U["Swagger UI: /docs"]
    O --> C["Consumidores: equipos, clientes y herramientas"]
    U --> E["Probar GET /api/health"]
    U --> G["Probar GET /api/cargos"]
```

OpenAPI describe operaciones y esquemas en un documento procesable. Swagger UI renderiza ese documento y permite enviar peticiones de prueba. El contrato de `GET /api/cargos` documenta una lista de `CargoResponse` para `200` y un objeto con `detail` para `503`. Las pruebas verifican también Swagger UI y la respuesta JSON documentada para `GET /api/health`.

[Contrato del catálogo](https://github.com/SantiagoAvila97/portfolio/blob/cfd6da466a0640e876c0f5b2b3bdd822b70df512/projects/gestion-empresarial/backend/src/gestion_empresarial_api/api/routes/cargos.py)

[Pruebas de Swagger UI y OpenAPI](https://github.com/SantiagoAvila97/portfolio/blob/972f40b53dcda2e83f2c6c57c8b4ab8ceb0d63d7/projects/gestion-empresarial/backend/tests/test_health.py)
