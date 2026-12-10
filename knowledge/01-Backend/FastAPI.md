# FastAPI

```mermaid
flowchart LR
    C["Cliente"] --> U["Uvicorn: servidor ASGI"]
    U --> F["FastAPI: aplicación"]
    F --> R["APIRouter: prefijo /api"]
    R --> E["Endpoint: GET /health"]
    R --> G["Endpoint: GET /cargos"]
```

**Implementado.** `main.py` crea `FastAPI` e incluye el router principal. Este compone el prefijo `/api` con los routers de salud y cargos. El decorador `@router.get("/health")` produce `GET /api/health`. En `GET /api/cargos`, FastAPI resuelve la [[Inyección de dependencias]], llama al manejador que usa el [[Repository]] y aplica el modelo de respuesta mediante [[Pydantic]].

## Ciclo de vida

El `lifespan` en `main.py` lee la configuración al arrancar y, si es válida, crea un `Engine` y guarda su `sessionmaker` en `app.state`. La creación del motor es diferida respecto a la conexión real. Durante el servicio, la fábrica crea sesiones por petición. Al apagar, el bloque `finally` retira la fábrica y ejecuta `engine.dispose()`.

La API puede arrancar aunque no tenga una fábrica configurada. Salud sigue respondiendo, mientras que el catálogo devuelve `503` si falta su dependencia.

La [[Configuración de entorno]] determina, al crear la aplicación, si también se registra el router de escritura. Los endpoints habilitados comparten el servidor, el documento OpenAPI y el ciclo de vida de la aplicación.

Uvicorn sirve la aplicación mediante ASGI. Como analogía en ASP.NET Core, Kestrel ocupa el rol de servidor HTTP y el enrutamiento de la aplicación elige el manejador.

[Aplicación y lifespan](https://github.com/SantiagoAvila97/portfolio/blob/b9dabfe482f16bd1011a5461ec6858ae215ea0cb/projects/gestion-empresarial/backend/src/gestion_empresarial_api/main.py) · [Router](https://github.com/SantiagoAvila97/portfolio/blob/b9dabfe482f16bd1011a5461ec6858ae215ea0cb/projects/gestion-empresarial/backend/src/gestion_empresarial_api/api/router.py) · [Lifespan en FastAPI](https://fastapi.tiangolo.com/advanced/events/)

Relacionado: [[REST y OpenAPI]] · [[Testing]]
