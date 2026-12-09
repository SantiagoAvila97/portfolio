# FastAPI

```mermaid
flowchart LR
    C["Cliente"] --> U["Uvicorn: servidor ASGI"]
    U --> F["FastAPI: aplicación"]
    F --> R["APIRouter: prefijo /api"]
    R --> E["Endpoint: GET /health"]
```

**Implementado.** `main.py` crea `FastAPI` e incluye el router principal. Este compone el prefijo `/api` con el router de salud. El decorador `@router.get("/health")` vincula método y ruta con `get_health`, así que la URL resultante es `/api/health`. El tipo de retorno aporta información al esquema OpenAPI.

Uvicorn sirve la aplicación mediante ASGI. Como analogía en ASP.NET Core, Kestrel ocupa el rol de servidor HTTP y el enrutamiento de la aplicación elige el manejador.

[Aplicación](https://github.com/SantiagoAvila97/portfolio/blob/972f40b53dcda2e83f2c6c57c8b4ab8ceb0d63d7/projects/gestion-empresarial/backend/src/gestion_empresarial_api/main.py) · [Router](https://github.com/SantiagoAvila97/portfolio/blob/972f40b53dcda2e83f2c6c57c8b4ab8ceb0d63d7/projects/gestion-empresarial/backend/src/gestion_empresarial_api/api/router.py) · [Endpoint](https://github.com/SantiagoAvila97/portfolio/blob/972f40b53dcda2e83f2c6c57c8b4ab8ceb0d63d7/projects/gestion-empresarial/backend/src/gestion_empresarial_api/api/routes/health.py)

Relacionado: [[REST y OpenAPI]] · [[SQLAlchemy]] · [[Testing]]
