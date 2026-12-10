# Diagnóstico de errores

Ubica primero el límite que falló. Un síntoma del navegador, un estado HTTP de la API y un fallo de conexión de PostgreSQL aportan evidencias distintas.

```mermaid
flowchart TD
    Start["La operación falla"] --> Seen{"¿Qué evidencia tengo?"}
    Seen -->|Navegador bloquea lectura| Cors["Network: revisar OPTIONS, Origin, método y headers"]
    Seen -->|Error de conexión PostgreSQL| Pg["Probar SELECT 1 y revisar configuración, SSL o red"]
    Seen -->|Respuesta HTTP| Status{"Código"}
    Status -->|401| Auth["Verificar el access token y el esquema Bearer"]
    Status -->|403| Role["Revisar UUID, roles y control de acceso local"]
    Status -->|404| Missing["Comprobar ruta e ID solicitado"]
    Status -->|409| Unique["Revisar nombre único, incluso en cargos inactivos"]
    Status -->|422| Input["Leer detail y corregir contrato de entrada"]
    Status -->|503| Dependency["Distinguir Auth de PostgreSQL por el detalle seguro"]
    Dependency -->|PostgreSQL| Pg
    Dependency -->|Supabase Auth| AuthHealth["Revisar disponibilidad y configuración del proveedor"]
    Pg -->|SELECT 1 exitoso| Table["Comprobar tabla y permisos de la operación"]
```

## Incidentes confirmados

| Síntoma | Evidencia y corrección |
| --- | --- |
| `ModuleNotFoundError` | Se ejecutó Python global sin el paquete instalado. Se usó el intérprete de `.venv` y se instaló el backend en editable. |
| Falló la conexión inicial | La configuración local todavía tenía el marcador de contraseña. Se sustituyó localmente, sin guardar el valor en el repositorio. |
| `503` en el primer listado | `SELECT 1` funcionaba y la tabla de cargos no existía. Después de aplicar la migración, el listado devolvió `200` con cinco filas. |
| Permisos inesperados en la práctica RBAC | Se identificó y corrigió una asignación invertida de roles entre los usuarios de prueba. Para verificar un caso similar, compara `id` y `roles` en `/api/auth/me` antes de probar las operaciones. |

Un `401` o `403` que el navegador no puede leer por CORS puede verse como un error de red. Inspecciona la pestaña Network antes de concluir que la falla original fue de autenticación o permisos. Un `503` por sí solo tampoco identifica cuál dependencia falló.

[[CORS|Diagnóstico CORS]] · [[HTTP|Estados HTTP]] · [[Testing|Comprobaciones aisladas]]

[Errores de la API](https://github.com/SantiagoAvila97/portfolio/blob/e8920501d8c84a8f29b127c6f8e048a29e1b8f50/projects/gestion-empresarial/backend/src/gestion_empresarial_api/api/dependencies.py) · [Contrato de cargos](https://github.com/SantiagoAvila97/portfolio/blob/e8920501d8c84a8f29b127c6f8e048a29e1b8f50/projects/gestion-empresarial/backend/src/gestion_empresarial_api/api/routes/cargos.py)
