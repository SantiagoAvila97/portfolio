# Middlewares

Un middleware envuelve la aplicación antes de que el router elija un endpoint. Puede inspeccionar o rechazar la petición y añadir encabezados a la respuesta. Una dependencia se resuelve para la operación que la declara, como la verificación de usuario o la sesión de base de datos.

En Portfolio, `CORSMiddleware` se registra al final para que sea el middleware de usuario exterior. Puede responder directamente a un preflight y añadir encabezados también cuando una petición real termina en `401` o `403`. Con las escrituras habilitadas, los controles de IP local y `TrustedHostMiddleware` siguen comprobando las peticiones reales antes de la ruta.

Un guard de Angular ayuda a navegar o a ocultar acciones en el cliente. El pipeline de middleware de ASP.NET Core es la analogía más cercana al procesamiento del servidor.

[[CORS|Ver el preflight y la petición de datos]] · [[FastAPI|Ver el pipeline en la aplicación]]

[Orden en create_app](https://github.com/SantiagoAvila97/portfolio/blob/e8920501d8c84a8f29b127c6f8e048a29e1b8f50/projects/gestion-empresarial/backend/src/gestion_empresarial_api/main.py)
