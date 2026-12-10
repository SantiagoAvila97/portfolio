from uuid import UUID

import pytest

from gestion_empresarial_api import main
from gestion_empresarial_api.api.dependencies import get_user_with_roles
from gestion_empresarial_api.schemas.auth import AuthenticatedUserWithRoles


@pytest.fixture
def make_authenticated_app(monkeypatch):
    monkeypatch.setenv("SUPABASE_URL", "")
    monkeypatch.setenv("SUPABASE_PUBLISHABLE_KEY", "")

    def create():
        app = main.create_app()
        app.dependency_overrides[get_user_with_roles] = lambda: AuthenticatedUserWithRoles(
            id=UUID("00000000-0000-4000-8000-000000000001"), roles=["administrador"]
        )
        return app

    return create
