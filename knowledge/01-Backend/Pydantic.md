# Pydantic

Pydantic valida y serializa datos a partir de tipos de Python. FastAPI toma `CargoCreate` y `CargoUpdate` de las firmas de las rutas para validar sus cuerpos. Usa `response_model` para serializar y documentar `CargoResponse`, como lista para la colección y como objeto para un cargo individual.

`CargoResponse` habilita `ConfigDict(from_attributes=True)`, por lo que Pydantic lee atributos de los objetos ORM devueltos por el endpoint. El [[Schema]] define qué campos forman parte de la respuesta pública.

[Declaración de las rutas](https://github.com/SantiagoAvila97/portfolio/blob/b9dabfe482f16bd1011a5461ec6858ae215ea0cb/projects/gestion-empresarial/backend/src/gestion_empresarial_api/api/routes/cargos.py) · [Configuración de los schemas](https://github.com/SantiagoAvila97/portfolio/blob/b9dabfe482f16bd1011a5461ec6858ae215ea0cb/projects/gestion-empresarial/backend/src/gestion_empresarial_api/schemas/cargo.py)
