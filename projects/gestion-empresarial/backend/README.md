# Gestión Empresarial API

Backend independiente para una aplicación de gestión empresarial. Expone un endpoint de salud, documentación interactiva y una comprobación de conexión a PostgreSQL.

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

## Ejecutar y verificar

```powershell
python -m uvicorn gestion_empresarial_api.main:app --host 127.0.0.1 --port 8000 --reload
```

En otra terminal de PowerShell puedes consultar el endpoint:

```powershell
curl.exe -i http://127.0.0.1:8000/api/health
```

`GET /api/health` devuelve HTTP 200 y `{"status": "ok"}` cuando la aplicación responde. La ruta funciona sin `DATABASE_URL` y no consulta PostgreSQL.

En [Swagger UI](http://127.0.0.1:8000/docs), abre `GET /api/health` y selecciona **Try it out** y **Execute**. La interfaz se genera a partir del [esquema OpenAPI](http://127.0.0.1:8000/openapi.json).

## Pruebas

```powershell
python -m pytest
```

Las pruebas verifican la respuesta de salud, la página de Swagger y el contrato publicado en OpenAPI. Se pueden ejecutar con el servidor detenido.

## Organización

- `src/gestion_empresarial_api/main.py` crea la aplicación FastAPI.
- `src/gestion_empresarial_api/api/router.py` agrupa las rutas bajo `/api`.
- `src/gestion_empresarial_api/api/routes/health.py` define el endpoint y su respuesta.
- `src/gestion_empresarial_api/database.py` configura el motor de SQLAlchemy y ejecuta la comprobación de PostgreSQL.
- `tests/` verifica el comportamiento HTTP de la API.

La instalación editable usa el código de `src/` y permite ejecutar la API y sus pruebas mediante las importaciones del paquete. `pyproject.toml` agrupa las dependencias de ejecución y las herramientas de desarrollo en el extra `dev`.
