# Gestión Empresarial API

Backend independiente para una aplicación de gestión empresarial. Expone un endpoint público de salud, un catálogo de cargos protegido por Supabase Auth, documentación interactiva y una comprobación de conexión a PostgreSQL.

## Instalación en PowerShell

Desde la raíz del monorepo `portfolio`, entra en `projects/gestion-empresarial/backend`. Usa Python 3.13 (validado con 3.13.17) y ejecuta desde esa carpeta los comandos de instalación, arranque y pruebas. El entorno virtual y las dependencias de este backend se gestionan en su propia carpeta.

```powershell
Set-Location .\projects\gestion-empresarial\backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

Si PowerShell bloquea la activación, ejecuta los comandos `python` de instalación, arranque y pruebas con `.\.venv\Scripts\python.exe`.

## Configurar Supabase y comprobar la conexión

Desde la carpeta del backend, crea `.env` a partir del ejemplo si aún no existe:

```powershell
if (-not (Test-Path -LiteralPath .env)) { Copy-Item .env.example .env }
```

En el panel del proyecto `gestion-empresarial`, abre **Connect** y elige **Session pooler**. Edita personalmente `DATABASE_URL` en tu `.env` local, que está excluido de Git. Copia del panel el usuario completo, el host y el nombre de la base de datos. Usa el puerto `5432`, cambia el prefijo a `postgresql+psycopg://` y conserva `sslmode=require` para exigir SSL. Sustituye el marcador de contraseña por la contraseña de la base de datos. Codifica en formato URL los caracteres reservados de la contraseña, por ejemplo `@` como `%40` y `#` como `%23`. Consulta la [guía de conexiones de Supabase](https://supabase.com/docs/guides/database/connecting-to-postgres).

Ejecuta la comprobación desde la carpeta del backend. Si `DATABASE_URL` ya existe en el entorno del proceso, tiene prioridad sobre el valor de `.env`.

```powershell
python -m gestion_empresarial_api.database
```

El comando abre una conexión, ejecuta `SELECT 1` y finaliza con código `0` si obtiene `1`. Si falta la configuración o la conexión falla, devuelve código `1` y muestra un mensaje sin imprimir la URL. Puedes ejecutarlo con el servidor detenido.

## Configurar Supabase Auth

En el mismo `.env` local, completa `SUPABASE_URL` con el origen HTTPS del proyecto y `SUPABASE_PUBLISHABLE_KEY` con su clave `sb_publishable_…`. Usa los datos de **Connect** o **Settings → API Keys** del mismo proyecto donde están los usuarios de prueba. Las variables del proceso tienen prioridad. La clave publicable identifica la aplicación ante Supabase. El access token identifica al usuario. El backend verifica ese token con la API de Auth en cada petición protegida.

### Probar la identidad en Swagger

Con la API local en marcha, ejecuta este bloque en PowerShell. La contraseña se solicita en un prompt protegido y el token se copia sin imprimirlo en la terminal.

```powershell
& {
    $authProject = [uri](Read-Host "URL HTTPS del proyecto, igual que SUPABASE_URL")
    if ($authProject.Scheme -ne "https" -or -not $authProject.Host -or
        $authProject.UserInfo -or $authProject.AbsolutePath -ne "/" -or
        $authProject.Query -or $authProject.Fragment) {
        throw "Introduce únicamente el origen HTTPS de tu proyecto."
    }

    $authKey = Read-Host "Clave publicable del proyecto (sb_publishable_...)"
    if ($authKey -cnotmatch '^sb_publishable_[A-Za-z0-9_-]+$') {
        throw "Introduce una clave publicable de Supabase."
    }

    $authEmail = Read-Host "Correo del usuario de prueba"
    $authPassword = Read-Host "Contraseña del usuario de prueba" -AsSecureString
    try {
        $credential = [pscredential]::new($authEmail, $authPassword)
        $request = @{
            Method = "Post"
            Uri = $authProject.GetLeftPart([System.UriPartial]::Authority) + "/auth/v1/token?grant_type=password"
            Headers = @{ apikey = $authKey }
            ContentType = "application/json"
            Body = @{ email = $authEmail; password = $credential.GetNetworkCredential().Password } | ConvertTo-Json -Compress
            MaximumRedirection = 0
            TimeoutSec = 10
            ErrorAction = "Stop"
        }
        $login = Invoke-RestMethod @request
        if (-not $login.access_token) { throw "La respuesta no incluye un token." }
        Set-Clipboard -Value $login.access_token -ErrorAction Stop
        Write-Host "Access token copiado temporalmente al portapapeles."
    } catch {
        Write-Warning "No se pudo completar el inicio de sesión. Revisa el proyecto y las credenciales de prueba."
    } finally {
        $authPassword.Dispose()
    }
}
```

1. Abre [Swagger UI](http://127.0.0.1:8000/docs), pulsa **Authorize** y pega solo el access token en **SupabaseBearer**, sin el prefijo `Bearer`. Confirma y prueba `GET /api/auth/me`. Debe responder `200` con el `id` verificado y la lista `roles`, que puede estar vacía. Para acceder a cargos necesitas un rol de la matriz de acceso.
2. Al terminar, usa **Authorize → Logout** para quitar el token de Swagger y limpia el portapapeles. Si tienes activado su historial, elimina también esa entrada. Si el token vence, repite el inicio de sesión. Las contraseñas y los tokens se introducen en los prompts y no se guardan en el repositorio.

## Preparar el catálogo de cargos

1. En **Data API → Exposed schemas**, verifica que `gestion_empresarial` quede fuera de la lista. Conserva la configuración de los demás esquemas.
2. Con autorización para modificar la base de datos, ejecuta una vez [`sql/001_create_cargos.sql`](sql/001_create_cargos.sql) completo desde el SQL Editor o con un cliente PostgreSQL. Usa el mismo rol propietario para ejecutar la migración y para la conexión del backend en este incremento.
3. Verifica que `SELECT count(*) FROM gestion_empresarial.cargos;` devuelva `5` y que la tabla tenga RLS habilitado y ninguna política. Los roles `anon`, `authenticated` y `service_role` deben carecer de `USAGE` en el esquema y `SELECT` en la tabla. Con un contexto de prueba de la Data API, la lectura directa de `cargos` debe rechazarse y no devolver filas.

El script crea el esquema y la tabla, restringe el acceso y carga los datos ficticios en una transacción. Si los objetos ya existen, PostgreSQL rechaza la migración. La aplicación no ejecuta el script al arrancar.

## Preparar la autorización por roles

1. Con autorización para modificar Supabase, ejecuta una vez [`sql/002_create_roles.sql`](sql/002_create_roles.sql) después de la migración de cargos. Mantén `gestion_empresarial` fuera de **Data API → Exposed schemas**. Ambas tablas tienen RLS y los roles de la Data API carecen de acceso directo.
2. En **Authentication → Users**, copia el UUID de cada usuario de prueba. Desde el backend y con `DATABASE_URL` apuntando al proyecto correcto, ejecuta el comando con los UUID reales:

```powershell
$adminId = Read-Host "UUID del usuario administrador"
$consultaId = Read-Host "UUID del usuario de consulta"
python -m gestion_empresarial_api.assign_roles --administrador $adminId --consulta $consultaId
```

Usa una conexión PostgreSQL con permisos de escritura sobre las tablas de roles. El comando requiere dos usuarios distintos, conserva las asignaciones anteriores y puede repetirse sin duplicarlas. Si falla una clave foránea, se revierten ambas asignaciones.

| Rol asignado | Lectura de cargos | Escritura de cargos |
| --- | --- | --- |
| `administrador` | Listado y detalle | Alta y edición cuando están habilitadas las escrituras locales |
| `consulta` | Listado y detalle | `403` cuando la ruta de escritura está habilitada |
| Sin roles | `403` | `403` cuando la ruta de escritura está habilitada |

La API verifica el token y consulta los roles por el UUID verificado en PostgreSQL. Un usuario con token válido y sin roles puede consultar `/api/auth/me`, que devuelve `roles: []`. Si PostgreSQL no puede consultar las asignaciones, la API responde `503` sin conceder acceso a cargos.

## Ejecutar y verificar

```powershell
python -m uvicorn gestion_empresarial_api.main:app --host 127.0.0.1 --port 8000 --no-proxy-headers --reload
```

En otra terminal de PowerShell puedes consultar el endpoint:

```powershell
curl.exe -i http://127.0.0.1:8000/api/health
curl.exe -i http://127.0.0.1:8000/api/cargos
```

`GET /api/health` devuelve HTTP 200 y `{"status": "ok"}` cuando la aplicación responde. Es público y funciona sin credenciales de Auth ni de PostgreSQL. `GET /api/auth/me` y todas las rutas de cargos requieren un access token válido. Sin él devuelven `401` con `WWW-Authenticate: Bearer`. Si Auth no puede verificarlo por un fallo del proveedor o de configuración, devuelven `503`.

`GET /api/cargos` devuelve HTTP 200 con los cargos activos e inactivos ordenados por ID ascendente. Cada registro incluye `id`, `nombre`, `descripcion` (puede ser `null`), `activo` y `creado_en` con zona horaria. Un catálogo vacío devuelve `[]`. Si falta una configuración válida o PostgreSQL no puede ejecutar la consulta, la ruta devuelve HTTP 503.

`GET /api/cargos/{id}` devuelve el cargo con esos mismos campos, incluso si está inactivo. Responde HTTP 404 para un ID que no existe y HTTP 422 para un ID que no sea un entero positivo de hasta `9223372036854775807`.

En [Swagger UI](http://127.0.0.1:8000/docs), abre cualquiera de las rutas y selecciona **Try it out** y **Execute**. La interfaz se genera a partir del [esquema OpenAPI](http://127.0.0.1:8000/openapi.json).

## Escribir cargos en desarrollo local

La aplicación arranca con las escrituras desactivadas. Para habilitar `POST` y `PATCH`, configura `CARGOS_DEV_WRITES_ENABLED=true` en tu `.env` local de desarrollo o en la terminal con `$env:CARGOS_DEV_WRITES_ENABLED = "true"`. La variable de la terminal tiene prioridad. Reinicia Uvicorn con el mismo comando de arriba y abre [Swagger UI local](http://127.0.0.1:8000/docs) para ver lecturas y escrituras.

Todas las operaciones de cargos usan `DATABASE_URL`. Las altas y ediciones afectan la base a la que apunta esa variable. Con las escrituras activadas, la aplicación exige un cliente y un encabezado `Host` locales, además del rol `administrador`. Mantén el servidor en `127.0.0.1`, sin proxies, túneles ni publicación externa.

Prueba la creación en Swagger con `POST /api/cargos` y `{"nombre":"Analista de Calidad","descripcion":"Turno diurno"}`. La respuesta `201` incluye el cargo activo y su URL en el encabezado `Location`. Usa el ID devuelto en `PATCH /api/cargos/{id}` y envía:

- `{"descripcion":"Turno nocturno"}` para editar la descripción.
- `{"descripcion":null}` para limpiarla.
- `{"activo":false}` para desactivar y después `{"activo":true}` para reactivar.

Un `PATCH` exitoso devuelve `200` y conserva los campos omitidos. La desactivación conserva la fila y el nombre ocupado. Un nombre duplicado devuelve `409`, un cuerpo inválido devuelve `422` y un fallo de acceso a PostgreSQL devuelve `503`. Los nombres se guardan sin espacios exteriores y conservan las mayúsculas que envíes.

Para volver al modo de lectura, cambia `CARGOS_DEV_WRITES_ENABLED` a `false` donde lo configuraste y reinicia Uvicorn. Las operaciones de escritura desaparecen de Swagger y devuelven `405`.

## CORS para desarrollo local

Configura `CORS_ALLOWED_ORIGINS` en el entorno del backend o en su `.env` local. La variable del proceso tiene prioridad. El ejemplo local es:

```dotenv
CORS_ALLOWED_ORIGINS=http://localhost:4200,http://127.0.0.1:4200
```

Añade cada origen de desarrollo por separado, con su esquema, host y puerto cuando corresponda. Usa comas como separador y evita comodines, rutas y barras finales. Si el valor falta o está vacío, ningún origen externo queda autorizado. Reinicia el backend tras cambiarlo.

El navegador puede usar `GET`, `POST` y `PATCH` con los encabezados `Authorization` y `Content-Type`. Puede leer `Location` en la respuesta de una alta. La configuración usa `allow_credentials=False`, ya que el frontend adjuntará el Bearer token explícitamente.

El middleware responde al preflight `OPTIONS` sin consultar Auth ni roles. Las solicitudes efectivas pasan por los controles locales, la autenticación y RBAC. Para un origen permitido, el navegador puede leer también las respuestas `401` y `403`. La lista CORS no habilita rutas de escritura ni concede permisos.

## Pruebas

```powershell
python -m pytest
```

Las pruebas verifican salud, el contrato Bearer, RBAC y el aislamiento entre sesiones. También cubren orígenes CORS permitidos y rechazados, preflight, errores de autenticación y acceso al encabezado `Location`. Usan Auth y PostgreSQL simulados y se pueden ejecutar con el servidor detenido y sin credenciales de Supabase.

## Organización

- `src/gestion_empresarial_api/main.py` crea FastAPI y gestiona el motor y la fábrica de sesiones durante el ciclo de vida de la aplicación.
- `src/gestion_empresarial_api/api/router.py` agrupa las rutas bajo `/api`.
- `api/routes/` publica las rutas HTTP. `api/dependencies.py` verifica la identidad, lee los roles y gestiona la sesión independiente de cada petición al catálogo.
- `models/`, `schemas/` y `repositories/` contienen el modelo de Cargo, los contratos de entrada y salida, y las operaciones de persistencia.
- `services/` coordina el catálogo y consulta a Supabase Auth mediante un cliente HTTP compartido.
- `src/gestion_empresarial_api/database.py` configura el motor de SQLAlchemy y ejecuta la comprobación de PostgreSQL.
- `tests/` verifica el comportamiento HTTP de la API.

La instalación editable usa el código de `src/` y permite ejecutar la API y sus pruebas mediante las importaciones del paquete. `pyproject.toml` agrupa las dependencias de ejecución y las herramientas de desarrollo en el extra `dev`.
