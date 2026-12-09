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
| 401 | Faltan credenciales válidas para autenticar la petición. |
| 403 | El servidor entiende la petición y deniega el acceso. |
| 404 | No encuentra un recurso o ruta que pueda devolver. |
| 409 | Hay un conflicto con el estado actual del recurso. |
| 500 | Un fallo inesperado del servidor impidió completar la petición. |

**Ejemplo real.** `GET /api/health` responde `200 OK` con `{"status":"ok"}`. En Angular, `HttpClient.get(..., { observe: 'response' })` permite inspeccionar estado, headers y body. El significado de salud se verifica por separado en la nota de Testing.

[Contrato del endpoint de salud](https://github.com/SantiagoAvila97/portfolio/blob/972f40b53dcda2e83f2c6c57c8b4ab8ceb0d63d7/projects/gestion-empresarial/backend/src/gestion_empresarial_api/api/routes/health.py)

Relacionado: [[REST y OpenAPI]]
