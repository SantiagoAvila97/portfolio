# SQLAlchemy

SQLAlchemy aporta el dialecto y el `Engine` que gestiona la obtención de conexiones. [[Psycopg]] es el driver que habla con PostgreSQL. La práctica usa SQLAlchemy Core para ejecutar SQL explícito mediante `text("SELECT 1")`.

```mermaid
flowchart LR
    F["FastAPI: integración futura de datos"] -.-> E["SQLAlchemy Engine"]
    K["Implementado: comando de comprobación"] --> E
    E --> P["Psycopg"]
    P --> S["PostgreSQL en Supabase"]
```

**Implementado.** `create_database_engine` construye el motor a partir de `DATABASE_URL`. `engine.connect()` obtiene la conexión dentro de un bloque `with`. Se ejecuta la consulta y se verifica que `scalar_one()` devuelva `1`. Al salir del bloque se libera la conexión y el comando dispone el motor en `finally`.

`pool_pre_ping=True` ayuda a detectar conexiones obsoletas al obtenerlas del pool. La consulta del comando es la comprobación explícita del recorrido completo. Como analogía, el proveedor relacional de EF Core también se apoya en un driver, aunque aquí se usa el motor de SQLAlchemy con SQL explícito.

[Código de conexión y comprobación](https://github.com/SantiagoAvila97/portfolio/blob/972f40b53dcda2e83f2c6c57c8b4ab8ceb0d63d7/projects/gestion-empresarial/backend/src/gestion_empresarial_api/database.py)
