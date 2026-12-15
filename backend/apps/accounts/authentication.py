from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import AuthenticationFailed


class ActiveUserJWTAuthentication(JWTAuthentication):
    """JWT authentication that blocks suspended or inactive accounts."""

    def get_user(self, validated_token):
        user = super().get_user(validated_token)
        if getattr(user, "is_suspended", False) or not user.is_active:
            raise AuthenticationFailed(
                "Account is suspended. Contact an administrator.",
                code="account_suspended",
            )
        return user
