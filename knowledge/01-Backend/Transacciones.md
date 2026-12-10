# Transacciones

## Persistencia y transacciones

Una transacción hace atómica una operación de escritura. Si termina con `commit`, PostgreSQL confirma los cambios. Si falla antes de confirmarse, `rollback` los revierte. En el catálogo, cada alta o edición abre su bloque `with session.begin():` en el service.

```mermaid
flowchart TD
    Begin["Service: session.begin()"] --> Write["Repository: add, flush y refresh"]
    Write --> Prepare["Construir CargoResponse"]
    Prepare --> Commit["Salir del bloque: commit"]
    Commit --> Success["Responder 201 o 200"]
    Write -->|falla antes de confirmar| Rollback["Rollback"]
    Prepare -->|falla| Rollback
    Commit -->|PostgreSQL rechaza la confirmación| Rollback
```

`flush()` envía SQL sin confirmar la transacción. `refresh()` relee la fila y permite obtener valores generados, como el ID o `creado_en`. El service construye `CargoResponse` dentro del bloque y lo devuelve solo después de un `commit` exitoso.

```mermaid
flowchart LR
    Service["Service: unidad de trabajo"] --> Repo["Repository: guardar Cargo"]
    Repo --> Model["Model Cargo: mapea la fila"]
    Repo --> Session["Session: flush, commit o rollback"]
    Session --> Engine["Engine y pool"]
    Engine --> Driver["Psycopg"]
    Driver --> DB["PostgreSQL"]
    Session -.->|cerrar y devolver conexión| Engine
```

En un alta exitosa se confirman los datos antes del `201`. Si el nombre ya existe, el repositorio encuentra la violación al escribir, el contexto revierte la transacción y la ruta responde `409`. Al terminar la dependencia de cargos, la sesión se cierra tanto en éxito como en rechazo. La sesión que consultó roles ya se había cerrado.

## Concurrencia

Dos altas simultáneas con el mismo nombre pueden superar una consulta previa de existencia. La restricción `UNIQUE` de PostgreSQL es la que impide confirmar ambas filas. El service verifica el código SQLSTATE `23505` y el diagnóstico exacto de `gestion_empresarial.cargos.cargos_nombre_key` antes de indicar conflicto. Si el primer intento se confirma, el otro revierte su escritura y devuelve `409`.

En `PATCH`, el repositorio también obtiene la fila con `with_for_update=True`. Eso coordina ediciones sobre la misma fila. La unicidad protege el nombre incluso cuando los intentos afectan filas distintas.

[Transacciones del service](https://github.com/SantiagoAvila97/portfolio/blob/b9dabfe482f16bd1011a5461ec6858ae215ea0cb/projects/gestion-empresarial/backend/src/gestion_empresarial_api/services/cargos.py) · [Restricción de la tabla](https://github.com/SantiagoAvila97/portfolio/blob/b9dabfe482f16bd1011a5461ec6858ae215ea0cb/projects/gestion-empresarial/backend/sql/001_create_cargos.sql) · [Transacciones de SQLAlchemy](https://docs.sqlalchemy.org/en/20/orm/session_basics.html)

La nota Schema compara CargoCreate, CargoUpdate, Cargo y CargoResponse en el apartado «Entrada, modelo y salida».
