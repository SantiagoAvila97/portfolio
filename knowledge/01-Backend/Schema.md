# Schema

Un schema de respuesta define qué recibe el cliente. `CargoResponse` declara `id`, `nombre` (hasta 100 caracteres), `descripcion` (presente y nullable), `activo` y `creado_en` (serializado como fecha y hora). Es el contrato del catálogo de lectura.

```mermaid
flowchart LR
    ORM["Cargo: objeto ORM"] -->|leer atributos| DTO["CargoResponse: contrato de salida"]
    DTO --> JSON["JSON para el cliente"]
    DTO --> OPENAPI["Esquema de respuesta en OpenAPI"]
```

| Capa | Ejemplo en Portfolio | Qué controla |
| --- | --- | --- |
| Persistencia | `Cargo` | Mapeo de columnas y restricciones como PK, identidad y unicidad. |
| Contrato HTTP | `CargoResponse` | Campos, tipos y forma del JSON que se documenta en OpenAPI. |

Una equivalencia en .NET es **entidad de EF Core y DTO de respuesta de ASP.NET Core**. Ambos pueden tener campos con los mismos nombres. El DTO puede evolucionar por separado del mapeo relacional. Aquí, “schema de respuesta” y “esquema PostgreSQL” son conceptos distintos.

[Schema de respuesta](https://github.com/SantiagoAvila97/portfolio/blob/cfd6da466a0640e876c0f5b2b3bdd822b70df512/projects/gestion-empresarial/backend/src/gestion_empresarial_api/schemas/cargo.py) · [Modelo de persistencia](https://github.com/SantiagoAvila97/portfolio/blob/cfd6da466a0640e876c0f5b2b3bdd822b70df512/projects/gestion-empresarial/backend/src/gestion_empresarial_api/models/cargo.py)
