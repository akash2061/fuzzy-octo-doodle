from urllib.parse import parse_qs

from channels.db import database_sync_to_async
from channels.middleware import BaseMiddleware
from django.contrib.auth.models import AnonymousUser
from rest_framework_simplejwt.exceptions import AuthenticationFailed, InvalidToken, TokenError

from apps.accounts.authentication import ActiveUserJWTAuthentication


def _extract_raw_token(scope: dict) -> str | None:
    query_string = scope.get("query_string", b"").decode("utf-8", errors="ignore")
    query_params = parse_qs(query_string)
    token_values = query_params.get("token")
    if token_values and token_values[0]:
        return token_values[0].strip()

    for header_name, header_value in scope.get("headers", ()):
        if header_name.lower() == b"authorization":
            decoded_value = header_value.decode("utf-8", errors="ignore").strip()
            parts = decoded_value.split(" ", 1)
            if len(parts) == 2 and parts[0].lower() == "bearer":
                return parts[1].strip()
    return None


@database_sync_to_async
def _resolve_user_from_token(raw_token: str | None):
    if not raw_token:
        return AnonymousUser()

    authenticator = ActiveUserJWTAuthentication()
    try:
        validated_token = authenticator.get_validated_token(raw_token)
        return authenticator.get_user(validated_token)
    except (InvalidToken, TokenError, AuthenticationFailed):
        return AnonymousUser()


class JWTWebSocketAuthMiddleware(BaseMiddleware):
    async def __call__(self, scope, receive, send):
        raw_token = _extract_raw_token(scope)
        scope["user"] = await _resolve_user_from_token(raw_token)
        return await super().__call__(scope, receive, send)
