from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import AuthenticationFailed

from config.constants import SUSPENDED_ACCOUNT_MESSAGE


class ActiveUserJWTAuthentication(JWTAuthentication):
    def get_user(self, validated_token):
        authenticated_user = super().get_user(validated_token)
        if getattr(authenticated_user, "is_suspended", False) or not authenticated_user.is_active:
            raise AuthenticationFailed(
                SUSPENDED_ACCOUNT_MESSAGE,
                code="account_suspended",
            )
        return authenticated_user
