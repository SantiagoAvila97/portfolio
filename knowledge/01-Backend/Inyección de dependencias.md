# Inyección de dependencias

En `get_cargos`, FastAPI resuelve la sesión antes de invocar el manejador:

```python
def get_cargos(session: Annotated[Session, Depends(get_session)]) -> Sequence[Cargo]:
```

`get_session` lee `app.state.session_factory`. Si no existe una fábrica configurada, devuelve un error HTTP 503. Si existe, abre una sesión con `with session_factory() as session` y la entrega con `yield`. Al terminar la petición se sale del contexto y la sesión se cierra, también si falla la consulta.

```mermaid
sequenceDiagram
    participant F as FastAPI
    participant D as get_session
    participant S as Fábrica de sesiones
    participant H as get_cargos
    F->>D: Resolver Depends
    D->>S: Crear sesión para esta petición
    D-->>F: yield session
    F->>H: get_cargos(session)
    H-->>F: Resultado o error
    F->>D: Finalizar dependencia
    D->>D: Salir del with y cerrar la sesión
```

[[SQLAlchemy]] gestiona la sesión y la conexión. La fábrica vive durante el ciclo de la aplicación, mientras que cada sesión pertenece a una petición. La analogía en ASP.NET Core es un `DbContext` con alcance por petición registrado mediante `AddDbContext`.

[Dependencia del backend](https://github.com/SantiagoAvila97/portfolio/blob/cfd6da466a0640e876c0f5b2b3bdd822b70df512/projects/gestion-empresarial/backend/src/gestion_empresarial_api/api/dependencies.py) · [Dependencias con yield en FastAPI](https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-with-yield/) · [Alcance de DbContext en EF Core](https://learn.microsoft.com/en-us/ef/core/miscellaneous/configuring-dbcontext)
