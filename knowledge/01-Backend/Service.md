# Service

El service coordina un caso de uso entre la ruta HTTP y el [[Repository]]. En Gestión Empresarial, la ruta recibe datos validados y traduce el resultado a HTTP. El service decide qué hacer y delimita la operación que se guarda en la base.

Los casos de escritura delimitan sus [[Transacciones]] en esta capa.

| Caso de uso | Qué decide el service |
| --- | --- |
| Buscar un cargo | Si no existe, lanza `CargoNotFound`. |
| Crear un cargo | Construye la entidad, pide guardarla y prepara la respuesta con los valores generados por la base. |
| Actualizar un cargo | Busca y bloquea la fila, aplica solo los campos enviados y prepara la respuesta. |
| Resolver una colisión de nombre | Reconoce la violación de la restricción del nombre y la traduce a `CargoNameConflict`. La ruta la convierte en `409`. |

En el listado, `get_cargos` sigue llamando al repositorio directamente. Es una consulta ordenada y no requiere coordinación adicional. En ASP.NET Core, un servicio de aplicación puede cumplir este mismo papel entre el controller y el acceso a datos.

[Service de cargos](https://github.com/SantiagoAvila97/portfolio/blob/b9dabfe482f16bd1011a5461ec6858ae215ea0cb/projects/gestion-empresarial/backend/src/gestion_empresarial_api/services/cargos.py) · [Traducción de errores en las rutas](https://github.com/SantiagoAvila97/portfolio/blob/b9dabfe482f16bd1011a5461ec6858ae215ea0cb/projects/gestion-empresarial/backend/src/gestion_empresarial_api/api/routes/cargos.py)
