# Arquitectura Backend

## Patrón estudiado

```mermaid
flowchart LR
    C["Controller"] --> S["Service"]
    S --> R["Repository"]
    R --> DB["Base de datos"]
```

| Pieza | Responsabilidad |
| --- | --- |
| Controller | Traduce HTTP a una llamada de aplicación y devuelve una respuesta HTTP. |
| Service | Coordina el caso de uso y aplica reglas de negocio. |
| Repository | Encapsula la lectura y escritura de datos para los casos de uso. |
| Base de datos | Persiste datos y aplica las restricciones definidas en el esquema. |

El middleware envuelve la atención de la petición y puede aplicar políticas transversales, como registrar latencia. Un controller de ASP.NET Core y un endpoint de FastAPI pueden desempeñar la misma función de entrada HTTP. Las reglas de negocio pertenecen al caso de uso.

## Implementado en Portfolio

La aplicación registra un router de API y delega la ruta de salud a un módulo dedicado. `get_health` devuelve un resultado fijo, por lo que este caso puede vivir en la capa HTTP. La comprobación de base de datos se ejecuta por separado. La separación en service y repository tiene sentido cuando aparezcan casos de uso y acceso a datos que encapsular.

[Composición del router](https://github.com/SantiagoAvila97/portfolio/blob/972f40b53dcda2e83f2c6c57c8b4ab8ceb0d63d7/projects/gestion-empresarial/backend/src/gestion_empresarial_api/api/router.py) · [Endpoint de salud](https://github.com/SantiagoAvila97/portfolio/blob/972f40b53dcda2e83f2c6c57c8b4ab8ceb0d63d7/projects/gestion-empresarial/backend/src/gestion_empresarial_api/api/routes/health.py)

Relacionado: [[Monorepo]]
