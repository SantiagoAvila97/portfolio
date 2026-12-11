# Autorización y RBAC

RBAC asigna permisos a roles y roles a usuarios. FastAPI obtiene el UUID verificado por Supabase Auth. Luego consulta los roles de ese UUID en PostgreSQL y decide el acceso de la ruta.

**Estado.** 10/10 verificaciones funcionales y automatizadas confirmadas por el usuario.

## Flujo de autorización

```mermaid
flowchart LR
    U["UUID autenticado"] --> D["get_user_with_roles"]
    D --> Q["Sesión corta: consultar usuario_roles"]
    Q --> R["Roles ordenados de PostgreSQL"]
    R --> Check{"require_roles: coincide algún rol"}
    Check -->|Sí| Access["Entrar a la ruta con su propia sesión"]
    Check -->|No| Deny["403"]
    Q -->|Falla la lectura| Down["503"]
```

La sesión de autorización se cierra antes de que el service inicie `session.begin()`. `/api/auth/me` puede devolver `roles: []` con `200` para un usuario autenticado, aunque las rutas de cargos le devuelvan `403`.

| Rol | GET de listado y detalle | POST y PATCH cuando se habilitan localmente |
| --- | --- | --- |
| `administrador` | Permitido | Permitido |
| `consulta` | Permitido | `403` |
| Sin asignación | `403` | `403` |

## Entidades de la migración

```mermaid
erDiagram
    AUTH_USERS ||--o{ USUARIO_ROLES : recibe
    ROLES ||--o{ USUARIO_ROLES : se_asigna
    AUTH_USERS {
        uuid id PK
    }
    ROLES {
        varchar nombre PK
    }
    USUARIO_ROLES {
        uuid usuario_id PK,FK
        varchar rol_nombre PK,FK
    }
```

`AUTH_USERS` representa `auth.users`. Las otras tablas pertenecen a `gestion_empresarial`. La PK compuesta impide repetir la misma asignación. Si se borra el usuario Auth, la FK elimina sus asignaciones en cascada. La migración habilita RLS y revoca privilegios directos de los roles de la Data API.

Ocultar un botón en Angular mejora la interfaz, pero el permiso se verifica en FastAPI porque un cliente puede enviar HTTP sin usar la interfaz.

[DDL versionado](https://github.com/SantiagoAvila97/portfolio/blob/e8920501d8c84a8f29b127c6f8e048a29e1b8f50/projects/gestion-empresarial/backend/sql/002_create_roles.sql) · [Consulta de roles](https://github.com/SantiagoAvila97/portfolio/blob/e8920501d8c84a8f29b127c6f8e048a29e1b8f50/projects/gestion-empresarial/backend/src/gestion_empresarial_api/repositories/roles.py) · [Dependencia require_roles](https://github.com/SantiagoAvila97/portfolio/blob/e8920501d8c84a8f29b127c6f8e048a29e1b8f50/projects/gestion-empresarial/backend/src/gestion_empresarial_api/api/dependencies.py)
