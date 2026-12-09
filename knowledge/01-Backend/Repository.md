# Repository

El repositorio concentra la consulta. `get_cargos` le pasa la sesión de la petición y recibe objetos `Cargo`. La ruta decide el estado HTTP y el esquema de respuesta.

```python
def list_cargos(session: Session) -> Sequence[Cargo]:
    return session.scalars(select(Cargo).order_by(Cargo.id)).all()
```

[[SQLAlchemy]] construye el `SELECT`. `scalars()` devuelve las entidades y `all()` materializa el resultado. La consulta ordena por ID e incluye cargos activos e inactivos. Un catálogo vacío produce una lista vacía.

El repositorio usa la sesión recibida. Su apertura y cierre pertenecen a la dependencia de FastAPI. En .NET, el papel es comparable al de un repositorio de lectura que recibe un `DbContext` y concentra la consulta. Esta ruta delega directamente en el repositorio porque todavía no coordina reglas de negocio.

[Consulta del catálogo](https://github.com/SantiagoAvila97/portfolio/blob/cfd6da466a0640e876c0f5b2b3bdd822b70df512/projects/gestion-empresarial/backend/src/gestion_empresarial_api/repositories/cargos.py) · [Ruta GET /api/cargos](https://github.com/SantiagoAvila97/portfolio/blob/cfd6da466a0640e876c0f5b2b3bdd822b70df512/projects/gestion-empresarial/backend/src/gestion_empresarial_api/api/routes/cargos.py)
