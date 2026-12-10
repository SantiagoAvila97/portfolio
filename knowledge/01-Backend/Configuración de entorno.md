# Configuración de entorno

La aplicación FastAPI de Gestión Empresarial usa una sola conexión `DATABASE_URL` hacia Supabase y un solo Swagger en `127.0.0.1:8000/docs`. `CARGOS_DEV_WRITES_ENABLED` controla qué rutas de escritura se registran al arrancar. El entorno del proceso tiene prioridad sobre `.env`.

```mermaid
flowchart LR
    Config["Entorno del proceso o .env"] --> Flag{"CARGOS_DEV_WRITES_ENABLED es true"}
    Flag -->|No: valor ausente, falso o inválido| Read["Rutas GET"]
    Flag -->|Sí| Write["GET, POST y PATCH en la misma app"]
    Read --> Docs["Swagger local y OpenAPI"]
    Write --> Docs
```

El ejemplo versionado declara `false`. Para probar escrituras, se usa `true` en el entorno local y se reinicia Uvicorn. Las escrituras modifican la base que indica `DATABASE_URL`. Con el flag activo, el código exige una IP de cliente de loopback y un encabezado `Host` local. Esa comprobación limita el uso a desarrollo, sin aportar identidad ni permisos por usuario.

`SUPABASE_URL` y `SUPABASE_PUBLISHABLE_KEY` configuran el proveedor de identidad. `CORS_ALLOWED_ORIGINS` define los orígenes permitidos en navegador. Las rutas de escritura, el acceso al proveedor Auth y la política del navegador son ajustes independientes. Los cambios se cargan al reiniciar el backend.

[Registro condicional de rutas](https://github.com/SantiagoAvila97/portfolio/blob/b9dabfe482f16bd1011a5461ec6858ae215ea0cb/projects/gestion-empresarial/backend/src/gestion_empresarial_api/main.py) · [Lectura de configuración](https://github.com/SantiagoAvila97/portfolio/blob/b9dabfe482f16bd1011a5461ec6858ae215ea0cb/projects/gestion-empresarial/backend/src/gestion_empresarial_api/settings.py) · [Configuración de ejemplo](https://github.com/SantiagoAvila97/portfolio/blob/b9dabfe482f16bd1011a5461ec6858ae215ea0cb/projects/gestion-empresarial/backend/.env.example)
