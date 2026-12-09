# Psycopg

Psycopg 3 es el driver de PostgreSQL que usa SQLAlchemy en este backend. El prefijo `postgresql+psycopg://` selecciona explícitamente el dialecto PostgreSQL con ese driver. `psycopg[binary]` instala la distribución binaria utilizada por el entorno.

Tanto en la comprobación `SELECT 1` como en el catálogo, SQLAlchemy gestiona la conexión y Psycopg transmite el SQL a PostgreSQL y recibe el resultado. El código pasa un límite de conexión de 10 segundos. El parámetro `sslmode=require` en la URL exige cifrado durante la conexión con [[Supabase]].

En la pila .NET con SQL Server, `Microsoft.Data.SqlClient` cumple el rol comparable de driver. Cada driver implementa el protocolo de su propia base de datos.

[Declaración del driver](https://github.com/SantiagoAvila97/portfolio/blob/972f40b53dcda2e83f2c6c57c8b4ab8ceb0d63d7/projects/gestion-empresarial/backend/pyproject.toml) · [Uso a través del Engine](https://github.com/SantiagoAvila97/portfolio/blob/972f40b53dcda2e83f2c6c57c8b4ab8ceb0d63d7/projects/gestion-empresarial/backend/src/gestion_empresarial_api/database.py)
