# CORS

CORS indica al navegador si una página puede leer una respuesta de otro origen. Un origen se compone de esquema, host y puerto. `http://localhost:4200` y `http://127.0.0.1:4200` son orígenes distintos, aunque ambos sean locales.

## Preflight y solicitud real

```mermaid
sequenceDiagram
    participant B as Navegador (origen local)
    participant C as CORSMiddleware
    participant A as FastAPI y controles locales
    Note over B,C: Si la petición requiere negociación previa
    B->>C: OPTIONS con Origin, método y headers solicitados
    C->>C: Comparar origen, método y headers con la lista
    alt Preflight rechazado
        C-->>B: 400, sin permiso para enviar la solicitud real
    else Preflight aceptado
        C-->>B: 200 y encabezados de permiso
        B->>C: Solicitud real con Origin y Authorization
        C->>A: Pasar a controles locales y a la ruta
        A->>A: Verificar identidad y roles en cargos
        A-->>C: Respuesta HTTP de la operación o del rechazo
        C-->>B: Respuesta con encabezados CORS del origen permitido
    end
```

El backend admite `GET`, `POST` y `PATCH`, acepta `Authorization` y `Content-Type` y expone `Location` al navegador. `allow_credentials=False` es compatible con el Bearer token que el cliente adjunta explícitamente. Los dos orígenes locales están en `.env.example` y pueden sustituirse por otros orígenes concretos mediante `CORS_ALLOWED_ORIGINS`.

Un preflight válido no abre una sesión ni verifica JWT o roles. La petición real conserva esos controles. Una solicitud de prueba con curl puede recibir HTTP incluso cuando un navegador impediría a JavaScript leer la respuesta.

**Estado.** El usuario confirmó la validación práctica (5/5) y el éxito de las pruebas específicas de CORS, que cubren preflight, errores `401/403` y `Location`. La integración real con Angular queda pendiente para Frontend Architecture.

[Middleware](https://github.com/SantiagoAvila97/portfolio/blob/e8920501d8c84a8f29b127c6f8e048a29e1b8f50/projects/gestion-empresarial/backend/src/gestion_empresarial_api/main.py) · [Configuración local](https://github.com/SantiagoAvila97/portfolio/blob/e8920501d8c84a8f29b127c6f8e048a29e1b8f50/projects/gestion-empresarial/backend/.env.example) · [Pruebas CORS](https://github.com/SantiagoAvila97/portfolio/blob/e8920501d8c84a8f29b127c6f8e048a29e1b8f50/projects/gestion-empresarial/backend/tests/test_cors.py)
