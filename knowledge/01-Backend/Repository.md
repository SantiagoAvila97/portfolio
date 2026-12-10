# Repository

El repositorio concentra las operaciones de persistencia. En el listado, `get_cargos` le pasa la sesión de la petición y recibe objetos `Cargo`. La ruta decide el estado HTTP y el esquema de respuesta.

```python
def list_cargos(session: Session) -> Sequence[Cargo]:
    return session.scalars(select(Cargo).order_by(Cargo.id)).all()
```

[[SQLAlchemy]] construye el `SELECT`. `scalars()` devuelve las entidades y `all()` materializa el resultado. La consulta ordena por ID e incluye cargos activos e inactivos. Un catálogo vacío produce una lista vacía.

Para la consulta individual, `find_cargo()` usa `session.get()` y permite solicitar un bloqueo de fila al editar. `save_cargo()` llama a `add()`, `flush()` y `refresh()`. El repositorio usa la sesión recibida. La dependencia de FastAPI la abre y cierra, y el service controla cuándo se confirma la escritura. En .NET, el papel es comparable al de un repositorio que recibe un `DbContext`.

[Persistencia del catálogo](https://github.com/SantiagoAvila97/portfolio/blob/b9dabfe482f16bd1011a5461ec6858ae215ea0cb/projects/gestion-empresarial/backend/src/gestion_empresarial_api/repositories/cargos.py) · [Rutas de cargos](https://github.com/SantiagoAvila97/portfolio/blob/b9dabfe482f16bd1011a5461ec6858ae215ea0cb/projects/gestion-empresarial/backend/src/gestion_empresarial_api/api/routes/cargos.py)
