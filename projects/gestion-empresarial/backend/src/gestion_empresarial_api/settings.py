import os
from pathlib import Path
from urllib.parse import urlsplit

from dotenv import load_dotenv


def read_setting(name: str) -> str:
    load_dotenv(dotenv_path=Path.cwd() / ".env")
    return os.getenv(name, "").strip()


def cors_allowed_origins() -> list[str]:
    origins = [item.strip() for item in read_setting("CORS_ALLOWED_ORIGINS").split(",")]
    origins = list(dict.fromkeys(origin for origin in origins if origin))
    for origin in origins:
        try:
            url = urlsplit(origin)
            valid = (
                url.scheme in {"http", "https"}
                and url.hostname
                and url.port != 0
                and url.username is None
                and url.password is None
                and not url.path
                and not any(character in origin for character in "*?#")
                and not any(character.isspace() for character in origin)
            )
        except ValueError:
            valid = False
        if not valid:
            raise ValueError(
                "CORS_ALLOWED_ORIGINS debe contener orígenes HTTP(S) explícitos, sin comodines ni rutas."
            )
    return origins
