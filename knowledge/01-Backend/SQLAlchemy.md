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

## Motor, fábrica y sesión

| Componente | Alcance y responsabilidad |
| --- | --- |
| `Engine` | Una instancia durante el ciclo de la aplicación. Mantiene el pool y obtiene conexiones mediante el driver. |
| `sessionmaker` | Fábrica enlazada al motor. Crea una sesión nueva por petición. |
| `Session` | Contexto ORM y transaccional de una petición. Obtiene una conexión al ejecutar la consulta y devuelve los recursos al pool al cerrarse. |

`create_database_engine` construye el motor a partir de `DATABASE_URL`. `pool_pre_ping=True` ayuda a detectar conexiones obsoletas cuando se obtienen del pool. Las consultas del catálogo no confirman cambios. Las escrituras usan [[Transacciones]] con `session.begin()`. En el comando independiente, `engine.connect()` delimita el uso de la conexión y `finally` dispone su propio motor después de comprobar que `scalar_one()` devuelve `1`. Como analogía, `DbContext` comparte con `Session` el papel de contexto de trabajo del ORM.

[Código de conexión y comprobación](https://github.com/SantiagoAvila97/portfolio/blob/b9dabfe482f16bd1011a5461ec6858ae215ea0cb/projects/gestion-empresarial/backend/src/gestion_empresarial_api/database.py) · [Fábrica y ciclo de vida](https://github.com/SantiagoAvila97/portfolio/blob/b9dabfe482f16bd1011a5461ec6858ae215ea0cb/projects/gestion-empresarial/backend/src/gestion_empresarial_api/main.py)
