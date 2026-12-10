import os
from pathlib import Path

from dotenv import load_dotenv


def read_setting(name: str) -> str:
    load_dotenv(dotenv_path=Path.cwd() / ".env")
    return os.getenv(name, "").strip()
