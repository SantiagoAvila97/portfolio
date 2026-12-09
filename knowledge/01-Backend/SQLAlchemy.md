# SQLAlchemy

SQLAlchemy aporta el dialecto y el `Engine` que gestiona la obtención de conexiones. [[Psycopg]] es el driver que habla con PostgreSQL. La prueba de conexión usa Core con `text("SELECT 1")`. El catálogo usa una sesión ORM y el [[Model]] `Cargo`.

```mermaid
flowchart LR
    F["FastAPI lifespan"] --> E["Engine de la aplicación"]
    F --> M["sessionmaker"]
    M --> U["Session por petición"]
    U -->|primer SELECT: obtiene conexión| E
    E --> P["Psycopg"]
    P --> S["PostgreSQL en Supabase"]
    K["Comando de comprobación"] --> CE["Su propio Engine"]
    CE --> P
```

| Componente | Alcance y responsabilidad |
| --- | --- |
| `Engine` | Una instancia durante el ciclo de la aplicación. Mantiene el pool y obtiene conexiones mediante el driver. |
| `sessionmaker` | Fábrica enlazada al motor. Crea una sesión nueva por petición. |
| `Session` | Contexto ORM y transaccional de una petición. Obtiene una conexión al ejecutar la consulta y devuelve los recursos al pool al cerrarse. |

`create_database_engine` construye el motor a partir de `DATABASE_URL`. `pool_pre_ping=True` ayuda a detectar conexiones obsoletas cuando se obtienen del pool. En el catálogo, la consulta es de solo lectura y no requiere `commit`. En el comando independiente, `engine.connect()` delimita el uso de la conexión y `finally` dispone su propio motor después de comprobar que `scalar_one()` devuelve `1`. Como analogía, `DbContext` comparte con `Session` el papel de contexto de trabajo del ORM.

[Código de conexión y comprobación](https://github.com/SantiagoAvila97/portfolio/blob/cfd6da466a0640e876c0f5b2b3bdd822b70df512/projects/gestion-empresarial/backend/src/gestion_empresarial_api/database.py) · [Fábrica y ciclo de vida](https://github.com/SantiagoAvila97/portfolio/blob/cfd6da466a0640e876c0f5b2b3bdd822b70df512/projects/gestion-empresarial/backend/src/gestion_empresarial_api/main.py)
