# REST y OpenAPI

Un recurso es una entidad o colección identificable. El endpoint combina un método y una ruta. CRUD describe operaciones sobre datos que suelen exponerse mediante métodos HTTP. Un segmento como `{id}` identifica un recurso en la ruta. Un parámetro de consulta como `?limit=20` modifica cómo se consulta una colección. El catálogo de Portfolio usa `{id}` para las operaciones sobre un cargo individual.

```mermaid
flowchart LR
    A["Rutas y tipos de FastAPI"] --> O["Contrato OpenAPI: /openapi.json"]
    O --> U["Swagger UI: /docs"]
    O --> C["Consumidores: equipos, clientes y herramientas"]
    U --> E["Probar GET /api/health"]
    U --> G["Probar GET /api/cargos"]
```

OpenAPI describe operaciones y esquemas en un documento procesable. Swagger UI renderiza ese documento y permite enviar peticiones de prueba. [[Pydantic]] aporta los schemas de entrada y de respuesta al contrato generado por FastAPI. Las escrituras aparecen en el mismo contrato cuando se habilitan localmente.

| Operación | Respuesta exitosa |
| --- | --- |
| `GET /api/cargos` | `200` con la lista ordenada por ID, incluidos los inactivos. |
| `GET /api/cargos/{id}` | `200` con el cargo. |
| `POST /api/cargos` | `201` con el cargo y el encabezado `Location` hacia su recurso. |
| `PATCH /api/cargos/{id}` | `200` con el cargo actualizado. |

**Desactivación lógica.** Enviar `{"activo": false}` por `PATCH` conserva la fila, su ID y la reserva del nombre. La lectura sigue mostrando el cargo y `{"activo": true}` lo reactiva. Una eliminación física quitaría la fila. El catálogo no ofrece esa operación.

[Contrato del catálogo](https://github.com/SantiagoAvila97/portfolio/blob/b9dabfe482f16bd1011a5461ec6858ae215ea0cb/projects/gestion-empresarial/backend/src/gestion_empresarial_api/api/routes/cargos.py)

[Pruebas de Swagger UI y OpenAPI](https://github.com/SantiagoAvila97/portfolio/blob/972f40b53dcda2e83f2c6c57c8b4ab8ceb0d63d7/projects/gestion-empresarial/backend/tests/test_health.py)
