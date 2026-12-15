from rest_framework.permissions import BasePermission


class IsActivePlayer(BasePermission):
    """Allows access only to authenticated, non-suspended users."""

    message = "Authentication required with an active account."

    def has_permission(self, request, view) -> bool:
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and user.is_active
            and not getattr(user, "is_suspended", False)
        )


class IsPlatformAdmin(BasePermission):
    """Allows access only to active platform administrators."""

    message = "Administrator privileges are required."

    def has_permission(self, request, view) -> bool:
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and user.is_active
            and not getattr(user, "is_suspended", False)
            and getattr(user, "is_admin_role", False)
        )
