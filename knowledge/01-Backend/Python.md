# Python

Portfolio se probó con Python 3.13.17. `pyproject.toml` declara Python `>=3.13`, Setuptools como backend de construcción y el extra `dev` para pruebas. El paquete importable vive bajo `src/`. La instalación editable permite que los cambios en ese código se reflejen al ejecutar el módulo desde el entorno.

```mermaid
flowchart LR
    P["pyproject.toml: paquete y dependencias"] --> I["pip install -e .[dev]"]
    I --> V[".venv: intérprete y paquetes instalados"]
    V --> A["Uvicorn o python -m"]
```

## Error real · ModuleNotFoundError

La comprobación falló al usar el Python global, donde el paquete `gestion_empresarial_api` no estaba instalado. El comando de módulo funciona con el intérprete de `.venv` después de instalar el paquete y sus dependencias. Desde la carpeta del backend:

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m gestion_empresarial_api.database
```

El segundo comando requiere una configuración de base de datos válida.

[Configuración del paquete y dependencias](https://github.com/SantiagoAvila97/portfolio/blob/972f40b53dcda2e83f2c6c57c8b4ab8ceb0d63d7/projects/gestion-empresarial/backend/pyproject.toml)

Relacionado: [[FastAPI]]
