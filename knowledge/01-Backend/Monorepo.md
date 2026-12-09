# Monorepo

Un monorepo organiza varios proyectos en un mismo repositorio, lo que facilita revisar cambios coordinados. Un polyrepo les da repositorios separados, con historial y permisos propios. La unidad de despliegue se decide por proyecto en cualquiera de los dos modelos.

## Patrón estudiado · tres despliegues independientes

```mermaid
flowchart TD
    M["Monorepo"]
    M --> S["Shell Angular"]
    M --> F["Microfrontend"]
    M --> B["Backend"]
    S --> DS["Despliegue del shell"]
    F --> DF["Despliegue del microfrontend"]
    B --> DB["Despliegue de la API"]
    S -.->|integra| F
    F -.->|consume HTTP| B
```

En esta arquitectura, el shell compone la experiencia de navegación, el microfrontend aporta una capacidad de negocio y el backend expone el contrato [[REST y OpenAPI|HTTP]]. La compatibilidad entre esos contratos importa cuando cada parte puede desplegarse por separado.

**Implementado en Portfolio.** El backend vive en `projects/gestion-empresarial/backend` con su propio `pyproject.toml`, comandos y pruebas. El shell, el microfrontend y los despliegues del diagrama corresponden al patrón estudiado.

[Árbol versionado de Portfolio](https://github.com/SantiagoAvila97/portfolio/tree/972f40b53dcda2e83f2c6c57c8b4ab8ceb0d63d7) · [README del backend](https://github.com/SantiagoAvila97/portfolio/blob/972f40b53dcda2e83f2c6c57c8b4ab8ceb0d63d7/projects/gestion-empresarial/backend/README.md)
