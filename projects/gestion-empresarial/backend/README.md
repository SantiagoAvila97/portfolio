# Gestión Empresarial API

Backend independiente para una aplicación de gestión empresarial. Expone un endpoint de salud, un catálogo de cargos de solo lectura, documentación interactiva y una comprobación de conexión a PostgreSQL.

## Instalación en PowerShell

Desde la raíz del monorepo `portfolio`, entra en `projects/gestion-empresarial/backend`. Usa Python 3.13 (validado con 3.13.17) y ejecuta desde esa carpeta los comandos de instalación, arranque y pruebas. El entorno virtual y las dependencias de este backend se gestionan en su propia carpeta.

```powershell
Set-Location .\projects\gestion-empresarial\backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

Si PowerShell bloquea la activación, ejecuta los comandos `python` de instalación, arranque y pruebas con `.\.venv\Scripts\python.exe`.

## Configurar Supabase y comprobar la conexión

Desde la carpeta del backend, crea `projects/gestion-empresarial/backend/.env` a partir del ejemplo:

```powershell
Copy-Item .env.example .env
```

En el panel del proyecto `gestion-empresarial`, abre **Connect** y elige **Session pooler**. Edita personalmente `DATABASE_URL` en tu `.env` local, que está excluido de Git. Copia del panel el usuario completo, el host y el nombre de la base de datos. Usa el puerto `5432`, cambia el prefijo a `postgresql+psycopg://` y conserva `sslmode=require` para exigir SSL. Sustituye el marcador de contraseña por la contraseña de la base de datos. Codifica en formato URL los caracteres reservados de la contraseña, por ejemplo `@` como `%40` y `#` como `%23`. Consulta la [guía de conexiones de Supabase](https://supabase.com/docs/guides/database/connecting-to-postgres).

Ejecuta la comprobación desde la carpeta del backend. Si `DATABASE_URL` ya existe en el entorno del proceso, tiene prioridad sobre el valor de `.env`.

```powershell
python -m gestion_empresarial_api.database
```

El comando abre una conexión, ejecuta `SELECT 1` y finaliza con código `0` si obtiene `1`. Si falta la configuración o la conexión falla, devuelve código `1` y muestra un mensaje sin imprimir la URL. Puedes ejecutarlo con el servidor detenido.

## Preparar el catálogo de cargos

1. En **Data API → Exposed schemas**, verifica que `gestion_empresarial` quede fuera de la lista. Conserva la configuración de los demás esquemas.
2. Con autorización para modificar la base de datos, ejecuta una vez [`sql/001_create_cargos.sql`](sql/001_create_cargos.sql) completo desde el SQL Editor o con un cliente PostgreSQL. Usa el mismo rol propietario para ejecutar la migración y para la conexión del backend en este incremento.
3. Verifica que `SELECT count(*) FROM gestion_empresarial.cargos;` devuelva `5` y que la tabla tenga RLS habilitado y ninguna política. Los roles `anon`, `authenticated` y `service_role` deben carecer de `USAGE` en el esquema y `SELECT` en la tabla. Con un contexto de prueba de la Data API, la lectura directa de `cargos` debe rechazarse y no devolver filas.

El script crea el esquema y la tabla, restringe el acceso y carga los datos ficticios en una transacción. Si los objetos ya existen, PostgreSQL rechaza la migración. La aplicación no ejecuta el script al arrancar.

## Ejecutar y verificar

```powershell
python -m uvicorn gestion_empresarial_api.main:app --host 127.0.0.1 --port 8000 --reload
```

En otra terminal de PowerShell puedes consultar el endpoint:

```powershell
curl.exe -i http://127.0.0.1:8000/api/health
curl.exe -i http://127.0.0.1:8000/api/cargos
```

`GET /api/health` devuelve HTTP 200 y `{"status": "ok"}` cuando la aplicación responde. La ruta funciona sin `DATABASE_URL` y no consulta PostgreSQL.

`GET /api/cargos` devuelve HTTP 200 con los cargos activos e inactivos ordenados por ID ascendente. Cada registro incluye `id`, `nombre`, `descripcion` (puede ser `null`), `activo` y `creado_en` con zona horaria. Un catálogo vacío devuelve `[]`. Si falta una configuración válida o PostgreSQL no puede ejecutar la consulta, la ruta devuelve HTTP 503.

`GET /api/cargos/{id}` devuelve el cargo con esos mismos campos, incluso si está inactivo. Responde HTTP 404 para un ID que no existe y HTTP 422 para un ID que no sea un entero positivo de hasta `9223372036854775807`.

En [Swagger UI](http://127.0.0.1:8000/docs), abre cualquiera de las rutas y selecciona **Try it out** y **Execute**. La interfaz se genera a partir del [esquema OpenAPI](http://127.0.0.1:8000/openapi.json).

## Escribir cargos en desarrollo local

El arranque estándar sirve las rutas de lectura. Usa el siguiente perfil para probar `POST` y `PATCH` en una base descartable de PostgreSQL local.

1. Crea una base local, por ejemplo `gestion_empresarial_dev`, y usa su rol propietario para la migración y para la aplicación. Si el servidor local no tiene los roles `anon`, `authenticated` y `service_role`, créalos sin inicio de sesión (`CREATE ROLE anon NOLOGIN;` y lo mismo para cada rol que falte). El SQL reutilizado de Supabase hace referencia a ellos.
2. Desde la carpeta del backend, ejecuta `psql -h 127.0.0.1 -U postgres -d gestion_empresarial_dev -v ON_ERROR_STOP=1 -f sql/001_create_cargos.sql`, ajustando el usuario si usas otro propietario. Verifica el host y el nombre de la base antes de aplicar el script.
3. Configura `CARGOS_DEV_DATABASE_URL` en el entorno de esa terminal o en tu `.env` local. El valor de ejemplo es `postgresql+psycopg://postgres:URL_ENCODED_PASSWORD@127.0.0.1:5432/gestion_empresarial_dev`. Sustituye el marcador en tu equipo. Este perfil admite únicamente hosts locales y una URL sin parámetros de consulta. `DATABASE_URL` sigue siendo la configuración del arranque estándar.
4. Ejecuta `python -m gestion_empresarial_api.dev`. El perfil escucha en `127.0.0.1:8001` y documenta las escrituras en [Swagger UI local](http://127.0.0.1:8001/docs). Úsalo sin proxies ni túneles que expongan ese puerto o que reenvíen la conexión PostgreSQL.

Prueba la creación en Swagger con `POST /api/cargos` y `{"nombre":"Analista de Calidad","descripcion":"Turno diurno"}`. La respuesta `201` incluye el cargo activo y su URL en el encabezado `Location`. Usa el ID devuelto en `PATCH /api/cargos/{id}` y envía:

- `{"descripcion":"Turno nocturno"}` para editar la descripción.
- `{"descripcion":null}` para limpiarla.
- `{"activo":false}` para desactivar y después `{"activo":true}` para reactivar.

Un `PATCH` exitoso devuelve `200` y conserva los campos omitidos. La desactivación conserva la fila y el nombre ocupado. Un nombre duplicado devuelve `409`, un cuerpo inválido devuelve `422` y un fallo de acceso a PostgreSQL devuelve `503`. Los nombres se guardan sin espacios exteriores y conservan las mayúsculas que envíes.

## Pruebas

```powershell
python -m pytest
```

Las pruebas verifican salud, Swagger, el contrato OpenAPI y el catálogo con sesiones sustituidas. Cubren lectura por ID, altas, cambios parciales, desactivación, reactivación y rollback ante errores. Se pueden ejecutar con el servidor detenido y sin credenciales de Supabase. Con el PostgreSQL local preparado, envía dos altas simultáneas con el mismo nombre nuevo para verificar la restricción real. Una debe devolver `201` y la otra `409`.

## Organización

- `src/gestion_empresarial_api/main.py` crea FastAPI y gestiona el motor y la fábrica de sesiones durante el ciclo de vida de la aplicación.
- `src/gestion_empresarial_api/api/router.py` agrupa las rutas bajo `/api`.
- `api/routes/` publica las rutas HTTP y `api/dependencies.py` abre y cierra la sesión de cada petición al catálogo.
- `models/`, `schemas/` y `repositories/` contienen el modelo de Cargo, los contratos de entrada y salida, y las operaciones de persistencia.
- `services/` coordina las operaciones del catálogo y sus transacciones. `dev.py` arranca el perfil local de escritura.
- `src/gestion_empresarial_api/database.py` configura el motor de SQLAlchemy y ejecuta la comprobación de PostgreSQL.
- `tests/` verifica el comportamiento HTTP de la API.

La instalación editable usa el código de `src/` y permite ejecutar la API y sus pruebas mediante las importaciones del paquete. `pyproject.toml` agrupa las dependencias de ejecución y las herramientas de desarrollo en el extra `dev`.
