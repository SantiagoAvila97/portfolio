# HTTP

Una petición combina método, URL, headers y, cuando aplica, body. La respuesta combina código de estado, headers y un body opcional. `Content-Type` describe el formato del contenido enviado y `Accept` expresa los formatos que el cliente puede consumir.

| Método | Uso en una API |
| --- | --- |
| GET | Consultar una representación. |
| POST | Enviar datos para su procesamiento, por ejemplo para crear un recurso. |
| PUT / PATCH | Reemplazar una representación / aplicar cambios parciales. |
| DELETE | Eliminar el recurso identificado por la URL. |

| Código | Qué comunica |
| --- | --- |
| 201 | Se creó un recurso. `POST /api/cargos` devuelve también `Location` con la URL del cargo nuevo. |
| 401 | Faltan credenciales válidas para autenticar la petición. |
| 403 | El servidor entiende la petición y deniega el acceso. |
| 404 | No encuentra un recurso o ruta que pueda devolver. En cargos, el ID es válido pero no existe. |
| 409 | Hay un conflicto con el estado actual. En cargos, el nombre ya existe, incluso si el cargo está inactivo. |
| 422 | La petición no cumple el contrato. Por ejemplo, un ID fuera de rango, un nombre vacío o un `PATCH` con cuerpo vacío. |
| 500 | Un fallo inesperado del servidor impidió completar la petición. |
| 503 | El servicio no puede atender la petición en ese momento. En el catálogo, se usa cuando la dependencia de datos no está disponible. |

**Ejemplo real.** `GET /api/health` responde `200 OK` con `{"status":"ok"}`. En Angular, `HttpClient.get(..., { observe: 'response' })` permite inspeccionar estado, headers y body. El significado de salud se verifica por separado en la nota de Testing.

## Incidente del catálogo

`GET /api/cargos` devolvió `503` con `{"detail":"La base de datos no está disponible."}`. Ese cuerpo es deliberadamente genérico. El código lo usa tanto si falta la fábrica de sesiones como si la consulta lanza `DBAPIError` o el pool agota su espera. El mensaje por sí solo no identifica cuál de esas situaciones ocurrió.

En el diagnóstico, `SELECT 1` devolvió `1` y `to_regclass('gestion_empresarial.cargos')` confirmó que la tabla no existía. Tras aplicar la migración, el endpoint devolvió `200` con cinco registros y salud siguió devolviendo `200`. Esas comprobaciones separaron la conectividad de la disponibilidad de la tabla.

[Traducción de errores del catálogo](https://github.com/SantiagoAvila97/portfolio/blob/b9dabfe482f16bd1011a5461ec6858ae215ea0cb/projects/gestion-empresarial/backend/src/gestion_empresarial_api/api/routes/cargos.py) · [Respuesta cuando falta la fábrica](https://github.com/SantiagoAvila97/portfolio/blob/b9dabfe482f16bd1011a5461ec6858ae215ea0cb/projects/gestion-empresarial/backend/src/gestion_empresarial_api/api/dependencies.py)

[Contrato del endpoint de salud](https://github.com/SantiagoAvila97/portfolio/blob/972f40b53dcda2e83f2c6c57c8b4ab8ceb0d63d7/projects/gestion-empresarial/backend/src/gestion_empresarial_api/api/routes/health.py)

Para recorrer el contrato y el procesamiento de solicitudes: [[REST y OpenAPI]] · [[Middlewares]]. Para investigar una respuesta inesperada, consulta [[Diagnóstico de errores]].
