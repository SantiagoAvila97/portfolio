# Router

`APIRouter` agrupa operaciones por método y ruta. El router principal aplica el prefijo `/api` y registra salud, autenticación y lectura de cargos. Cuando el flag de desarrollo está habilitado, `create_app()` incluye también `write_router`.

| Operación | Manejador |
| --- | --- |
| `GET /api/health` | Devuelve salud sin consultar dependencias externas. |
| `GET /api/auth/me` | Devuelve el UUID verificado y sus roles. |
| `GET /api/cargos` | Lista desde el repositorio. |
| `GET /api/cargos/{id}`, `POST` y `PATCH` | Delegan en el [[Service]] de cargos. |

Ambos routers de cargos aplican dependencias de [[Seguridad]]. Una ruta combina método y path, así que el mismo path de colección puede servir un `GET` y un `POST` con contratos distintos. Las rutas declaran los modelos de [[Pydantic]] que dan forma a esos contratos. En ASP.NET Core, la composición de rutas y atributos cumple un papel similar.

[Router principal](https://github.com/SantiagoAvila97/portfolio/blob/e8920501d8c84a8f29b127c6f8e048a29e1b8f50/projects/gestion-empresarial/backend/src/gestion_empresarial_api/api/router.py) · [Rutas de cargos](https://github.com/SantiagoAvila97/portfolio/blob/e8920501d8c84a8f29b127c6f8e048a29e1b8f50/projects/gestion-empresarial/backend/src/gestion_empresarial_api/api/routes/cargos.py)
