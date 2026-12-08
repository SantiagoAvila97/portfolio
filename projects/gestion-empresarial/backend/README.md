# Gestión Empresarial API

Backend independiente para una aplicación de gestión empresarial. El primer incremento expone un endpoint de salud y documentación interactiva.

## Instalación en PowerShell

Desde la raíz del monorepo `portfolio`, entra en `projects/gestion-empresarial/backend`. Usa Python 3.13 (validado con 3.13.17) y ejecuta desde esa carpeta los comandos de instalación, arranque y pruebas. El entorno virtual y las dependencias de este backend se gestionan en su propia carpeta.

```powershell
Set-Location .\projects\gestion-empresarial\backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

Si PowerShell bloquea la activación, ejecuta los comandos `python` de instalación, arranque y pruebas con `.\.venv\Scripts\python.exe`.

## Ejecutar y verificar

```powershell
python -m uvicorn gestion_empresarial_api.main:app --host 127.0.0.1 --port 8000 --reload
```

En otra terminal de PowerShell puedes consultar el endpoint:

```powershell
curl.exe -i http://127.0.0.1:8000/api/health
```

`GET /api/health` devuelve HTTP 200 y `{"status": "ok"}` cuando la aplicación responde.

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
- `tests/` verifica el comportamiento HTTP de la API.

La instalación editable usa el código de `src/` y permite ejecutar la API y sus pruebas mediante las importaciones del paquete. `pyproject.toml` agrupa las dependencias de ejecución y las herramientas de desarrollo en el extra `dev`.
