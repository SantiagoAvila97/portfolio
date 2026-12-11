# Schema

El catálogo usa schemas independientes para crear, editar y responder. El modelo ORM `Cargo` sigue representando la fila persistida.

| Schema | Contrato |
| --- | --- |
| `CargoCreate` | Requiere `nombre` y admite `descripcion` opcional. PostgreSQL genera `id`, `activo=true` y `creado_en`. |
| `CargoUpdate` | Admite cambios en `nombre`, `descripcion` o `activo`. Rechaza un cuerpo vacío, campos extra y `null` en nombre o activo. |
| `CargoResponse` | Devuelve `id`, `nombre`, `descripcion` nullable, `activo` y `creado_en` como fecha y hora. |

Los schemas de entrada recortan los espacios de los extremos del nombre y requieren de 1 a 100 caracteres cuando se envía.

## Entrada, modelo y salida

```mermaid
flowchart LR
    POST["POST: CargoCreate"] --> UseCase["Service aplica campos validados"]
    PATCH["PATCH: CargoUpdate"] --> UseCase
    UseCase --> ORM
    ORM <-->|mapeo y persistencia| Row["Fila PostgreSQL"]
    ORM["Cargo: objeto ORM"] -->|leer atributos| DTO["CargoResponse: contrato de salida"]
    DTO --> JSON["JSON para el cliente"]
    DTO --> OPENAPI["Esquema de respuesta en OpenAPI"]
```

| Capa | Ejemplo en Portfolio | Qué controla |
| --- | --- | --- |
| Persistencia | `Cargo` | Mapeo de columnas y restricciones como PK, identidad y unicidad. |
| Contrato HTTP | `CargoResponse` | Campos, tipos y forma del JSON que se documenta en OpenAPI. |

Una equivalencia en .NET es **entidad de EF Core y DTO de respuesta de ASP.NET Core**. Ambos pueden tener campos con los mismos nombres. El DTO puede evolucionar por separado del mapeo relacional. Aquí, “schema de respuesta” y “esquema PostgreSQL” son conceptos distintos.

**Estado de aprendizaje.** La evaluación final de Seguridad esencial confirmó la comprensión de la diferencia entre el Model de persistencia y el Schema de la API.

## Actualización parcial

El service aplica `data.model_dump(exclude_unset=True)` a `CargoUpdate`. Si el cliente omite `descripcion`, se conserva el valor existente. Si envía `{"descripcion": null}`, se limpia. `{"activo": false}` también se conserva en el diccionario porque el cliente lo envió explícitamente.

[Schemas del catálogo](https://github.com/SantiagoAvila97/portfolio/blob/b9dabfe482f16bd1011a5461ec6858ae215ea0cb/projects/gestion-empresarial/backend/src/gestion_empresarial_api/schemas/cargo.py) · [Aplicación de los campos en el service](https://github.com/SantiagoAvila97/portfolio/blob/b9dabfe482f16bd1011a5461ec6858ae215ea0cb/projects/gestion-empresarial/backend/src/gestion_empresarial_api/services/cargos.py) · [Campos omitidos en Pydantic](https://docs.pydantic.dev/latest/concepts/serialization/#excluding-and-including-fields-based-on-their-value)
