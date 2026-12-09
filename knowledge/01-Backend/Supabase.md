# Supabase

Para esta práctica, Supabase aporta PostgreSQL administrado. El backend se conecta por el protocolo PostgreSQL mediante Psycopg, a través de SQLAlchemy. La contraseña es la de la base de datos.

| Modalidad estudiada | Datos de conexión |
| --- | --- |
| Directa | Host de la base de datos y usuario definidos para conexión directa. Según el plan y la red, puede requerir IPv6 o el complemento IPv4. |
| Session pooler | Host y usuario del panel **Connect → Session pooler**. El puerto habitual es `5432`. El hostname y el formato del usuario distinguen este modo de la conexión directa. |

## Configuración local

`DATABASE_URL` lleva el esquema del driver, las credenciales de PostgreSQL, el host y los parámetros de conexión. `sslmode=require` exige cifrado. El `.env.example` versionado muestra un ejemplo con marcadores para Session pooler. El `.env` local contiene los valores efectivos y Git lo ignora. `python-dotenv` carga ese archivo desde el directorio de trabajo al ejecutar el comando. Una variable `DATABASE_URL` ya definida en el proceso tiene prioridad.

**Error real.** La URL tenía host, usuario, puerto y SSL correctos, pero todavía incluía el marcador de contraseña. Para completar la configuración, se sustituye el marcador solo en el archivo local y se codifican los caracteres reservados de la contraseña, por ejemplo `@` como `%40`. La comprobación se ejecuta con el comando de la nota Testing desde el backend.

[Instrucciones del backend](https://github.com/SantiagoAvila97/portfolio/blob/972f40b53dcda2e83f2c6c57c8b4ab8ceb0d63d7/projects/gestion-empresarial/backend/README.md) · [Modalidades de conexión de Supabase](https://supabase.com/docs/guides/database/connecting-to-postgres)
