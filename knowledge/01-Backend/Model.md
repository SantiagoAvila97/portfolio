# Model

`Cargo` es una clase declarativa que mapea `gestion_empresarial.cargos`. `Mapped` indica el tipo de atributo y `mapped_column` describe la columna cuando hace falta configurar su representación SQL.

```python
id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
nombre: Mapped[str] = mapped_column(String(100), unique=True)
descripcion: Mapped[str | None] = mapped_column(Text)
```

El modelo también declara `activo` con valor predeterminado del servidor y `creado_en` como fecha con zona horaria. La migración crea la tabla y aplica esas reglas en PostgreSQL. Cargar la clase ORM no crea tablas. La responsabilidad es comparable a la de una entidad y su configuración de mapeo en EF Core.

[Modelo Cargo](https://github.com/SantiagoAvila97/portfolio/blob/cfd6da466a0640e876c0f5b2b3bdd822b70df512/projects/gestion-empresarial/backend/src/gestion_empresarial_api/models/cargo.py) · [Migración que crea la tabla](https://github.com/SantiagoAvila97/portfolio/blob/cfd6da466a0640e876c0f5b2b3bdd822b70df512/projects/gestion-empresarial/backend/sql/001_create_cargos.sql)
