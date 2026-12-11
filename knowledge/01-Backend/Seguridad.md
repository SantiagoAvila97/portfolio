# Seguridad

**Estado.** Clase 06 — Seguridad esencial finalizada. El usuario confirmó un resultado de 8/8 (100%) en la evaluación final.
El catálogo usa dos decisiones separadas. La [[Autenticación]] resuelve quién envía la petición. La [[Autorización y RBAC|autorización]] decide si ese UUID puede ejecutar la operación.

| Límite | Decisión en Gestión Empresarial |
| --- | --- |
| Proveedor de identidad | Supabase Auth verifica el access token. |
| API | El backend consulta roles en PostgreSQL y aplica permisos en cada ruta protegida. |
| Base de datos | El esquema privado, los permisos SQL y RLS limitan accesos directos. |
| Desarrollo local | Las rutas de escritura se registran con un flag y exigen acceso local. |

`GET /api/health` permanece público con una respuesta de estado. `GET /api/auth/me` permite comprobar el UUID y los roles de una identidad válida. Las rutas de cargos también exigen el rol de la operación.

El origen permitido en el navegador, una identidad válida y el permiso sobre una ruta responden preguntas diferentes. Para repasar, empieza en Autenticación y sigue de UUID a roles.

[Dependencias de seguridad](https://github.com/SantiagoAvila97/portfolio/blob/e8920501d8c84a8f29b127c6f8e048a29e1b8f50/projects/gestion-empresarial/backend/src/gestion_empresarial_api/api/dependencies.py) · [Rutas de cargos](https://github.com/SantiagoAvila97/portfolio/blob/e8920501d8c84a8f29b127c6f8e048a29e1b8f50/projects/gestion-empresarial/backend/src/gestion_empresarial_api/api/routes/cargos.py)
