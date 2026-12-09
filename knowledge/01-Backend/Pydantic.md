# Pydantic

Pydantic valida y serializa datos a partir de tipos de Python. En `GET /api/cargos`, FastAPI usa `response_model=list[CargoResponse]` para validar la respuesta, serializarla a JSON y describirla en OpenAPI.

`CargoResponse` habilita `ConfigDict(from_attributes=True)`, por lo que Pydantic lee atributos de los objetos ORM devueltos por el endpoint. El [[Schema]] define qué campos forman parte de la respuesta pública.

[Declaración de la ruta](https://github.com/SantiagoAvila97/portfolio/blob/cfd6da466a0640e876c0f5b2b3bdd822b70df512/projects/gestion-empresarial/backend/src/gestion_empresarial_api/api/routes/cargos.py) · [Configuración de CargoResponse](https://github.com/SantiagoAvila97/portfolio/blob/cfd6da466a0640e876c0f5b2b3bdd822b70df512/projects/gestion-empresarial/backend/src/gestion_empresarial_api/schemas/cargo.py)
