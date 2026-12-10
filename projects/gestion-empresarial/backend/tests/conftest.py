from uuid import UUID

import pytest

from gestion_empresarial_api import main
from gestion_empresarial_api.api.dependencies import get_current_user
from gestion_empresarial_api.schemas.auth import AuthenticatedUser


@pytest.fixture
def make_authenticated_app(monkeypatch):
    monkeypatch.setenv("SUPABASE_URL", "")
    monkeypatch.setenv("SUPABASE_PUBLISHABLE_KEY", "")

    def create():
        app = main.create_app()
        app.dependency_overrides[get_current_user] = lambda: AuthenticatedUser(
            id=UUID("00000000-0000-4000-8000-000000000001")
        )
        return app

    return create
