# Autenticación

Supabase Auth es el proveedor de identidad. El usuario inicia sesión allí y el cliente presenta el access token a FastAPI. El backend verifica la identidad con el servicio del proyecto en cada petición protegida.

**Estado.** 4/4 verificaciones funcionales confirmadas por el usuario.

## De inicio de sesión a identidad verificada

```mermaid
sequenceDiagram
    participant U as Usuario y cliente
    participant S as Supabase Auth
    participant B as FastAPI HTTPBearer
    participant D as get_current_user
    U->>S: Iniciar sesión de usuario de prueba
    S-->>U: Access token para la sesión
    U->>B: Solicitud con Authorization Bearer
    B->>D: Credenciales extraídas o ausentes
    alt Token ausente o malformado
        D-->>U: 401 y WWW-Authenticate Bearer
    else Token presente
        D->>S: GET /auth/v1/user con apikey y Bearer
        alt Token válido
            S-->>D: Identidad verificada
            D->>D: Validar UUID
            D-->>B: Usuario autenticado para la siguiente dependencia
        else Token rechazado
            S-->>D: Rechazo del token
            D-->>U: 401 y WWW-Authenticate Bearer
        else Proveedor indisponible
            S-->>D: Fallo, timeout o respuesta no utilizable
            D-->>U: 503 con detalle genérico
        end
    end
```

`HTTPBearer(auto_error=False)` extrae la credencial y permite que `get_current_user` decida el estado de error. El cliente HTTP de la aplicación usa un timeout de 5 segundos. La clave publicable identifica la aplicación ante Supabase, mientras el Bearer representa al usuario.

**Contrato local.** Swagger usa **Authorize**; se pega el access token, sin el prefijo. `/api/auth/me` añade los roles consultados por UUID en PostgreSQL. El cliente y el backend no necesitan guardar contraseñas para ese recorrido.

[[JWT|Anatomía del token]]

La nota Autorización y RBAC continúa el recorrido desde el UUID hasta los permisos.

[Verificación del usuario](https://github.com/SantiagoAvila97/portfolio/blob/e8920501d8c84a8f29b127c6f8e048a29e1b8f50/projects/gestion-empresarial/backend/src/gestion_empresarial_api/services/supabase_auth.py) · [Inicio de sesión local en el README](https://github.com/SantiagoAvila97/portfolio/blob/e8920501d8c84a8f29b127c6f8e048a29e1b8f50/projects/gestion-empresarial/backend/README.md)
