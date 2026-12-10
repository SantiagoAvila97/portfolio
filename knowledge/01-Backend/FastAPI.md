# FastAPI

```mermaid
flowchart LR
    C["Cliente"] --> U["Uvicorn: servidor ASGI"]
    U --> F["FastAPI: aplicación"]
    F --> R["APIRouter: prefijo /api"]
    R --> E["Endpoint: GET /health"]
    R --> G["Endpoint: GET /cargos"]
```

**Implementado.** `main.py` crea `FastAPI` e incluye el [[Router]] principal. Este compone el prefijo `/api` con los routers de salud, autenticación y cargos. Los middlewares envuelven las rutas. En `GET /api/cargos`, FastAPI usa [[Inyección de dependencias]] para los controles de seguridad y las sesiones, llama al manejador y aplica el modelo de respuesta mediante Pydantic.

## Ciclo de vida de FastAPI

```mermaid
flowchart TD
    Import["Importar main y llamar create_app"] --> Routes["Registrar rutas y middlewares"]
    Routes --> Startup["Startup: entrar al lifespan"]
    Startup --> Settings["Leer configuración de PostgreSQL y Auth"]
    Settings --> Engine["Crear Engine y sessionmaker si hay configuración"]
    Settings --> Auth["Crear cliente HTTP de Auth si hay configuración"]
    Engine --> Ready["Aplicación lista para muchas peticiones"]
    Auth --> Ready
    Ready --> Request["Petición: dependencias abren y cierran sus sesiones"]
    Request -->|Siguiente petición| Ready
    Ready --> Shutdown["Shutdown: salir del lifespan"]
    Shutdown --> Cleanup["Cerrar cliente HTTP, disponer Engine y retirar referencias"]
```

Al importar `main`, `create_app()` configura el router y los middlewares. Al arrancar Uvicorn, `lifespan` prepara el motor y la fábrica en `app.state` y el cliente HTTP de Auth si sus ajustes son válidos. Crear el motor no abre todavía una conexión PostgreSQL. `AsyncExitStack` libera el cliente HTTP y el motor al apagar. Las referencias en `app.state` se retiran en `finally`.

Ese ciclo aloja muchas peticiones. La fábrica y el cliente Auth se comparten durante la ejecución, mientras que la lectura de roles y la operación de cargos abren y cierran sus propias sesiones. La API puede arrancar sin una de sus configuraciones y responder salud. Las rutas protegidas devuelven `503` si necesitan un recurso indisponible.

La [[Configuración de entorno]] determina, al crear la aplicación, si también se registra el router de escritura. Los endpoints habilitados comparten el servidor, el documento OpenAPI y el ciclo de vida de la aplicación.

Uvicorn sirve la aplicación mediante ASGI. Como analogía en ASP.NET Core, Kestrel ocupa el rol de servidor HTTP y el enrutamiento de la aplicación elige el manejador.

[Aplicación y lifespan](https://github.com/SantiagoAvila97/portfolio/blob/b9dabfe482f16bd1011a5461ec6858ae215ea0cb/projects/gestion-empresarial/backend/src/gestion_empresarial_api/main.py) · [Router](https://github.com/SantiagoAvila97/portfolio/blob/b9dabfe482f16bd1011a5461ec6858ae215ea0cb/projects/gestion-empresarial/backend/src/gestion_empresarial_api/api/router.py) · [Lifespan en FastAPI](https://fastapi.tiangolo.com/advanced/events/)

Para comprobar este recorrido: [[Testing]].
