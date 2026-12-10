import re

import httpx
from pydantic import ValidationError

from gestion_empresarial_api.schemas.auth import AuthenticatedUser


class TokenRejected(Exception):
    pass


class AuthUnavailable(Exception):
    pass


TOKEN_ERROR_CODES = (
    "bad_jwt",
    "no_authorization",
    "session_expired",
    "session_not_found",
    "user_banned",
    "user_not_found",
)


def supabase_user_endpoint(project_url: str, publishable_key: str) -> httpx.URL | None:
    if not re.fullmatch(r"sb_publishable_[A-Za-z0-9_-]+", publishable_key):
        return None
    try:
        origin = httpx.URL(project_url)
    except httpx.InvalidURL:
        return None
    if (
        origin.scheme != "https"
        or not origin.host
        or origin.userinfo
        or origin.raw_path != b"/"
        or origin.fragment
    ):
        return None
    return origin.copy_with(path="/auth/v1/user")


class SupabaseAuth:
    def __init__(
        self, client: httpx.AsyncClient, user_endpoint: httpx.URL, publishable_key: str
    ) -> None:
        self.client = client
        self.user_endpoint = user_endpoint
        self.publishable_key = publishable_key

    async def get_user(self, token: str) -> AuthenticatedUser:
        try:
            response = await self.client.get(
                self.user_endpoint,
                headers={"apikey": self.publishable_key, "Authorization": f"Bearer {token}"},
            )
        except httpx.RequestError:
            raise AuthUnavailable from None

        if response.status_code == 200:
            try:
                return AuthenticatedUser.model_validate_json(response.content)
            except ValidationError:
                raise AuthUnavailable from None

        if response.status_code in {400, 401, 403, 404, 422}:
            try:
                error = response.json()
            except ValueError:
                error = {}
            if isinstance(error, dict):
                code = error.get("error_code") or error.get("code")
                message = error.get("message")
                if code == "invalid_api_key" or message in (
                    "Invalid API key",
                    "No API key found in request",
                ):
                    raise AuthUnavailable
                if code in TOKEN_ERROR_CODES:
                    raise TokenRejected
            if response.status_code in {401, 403}:
                raise TokenRejected

        raise AuthUnavailable
