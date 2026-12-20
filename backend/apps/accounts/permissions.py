from rest_framework.permissions import BasePermission


def is_active_authenticated_user(user) -> bool:
    return bool(
        user
        and user.is_authenticated
        and user.is_active
        and not getattr(user, "is_suspended", False)
    )


class IsActivePlayer(BasePermission):
    message = "Authentication required with an active account."

    def has_permission(self, request, view) -> bool:
        return is_active_authenticated_user(request.user)


class IsPlatformAdmin(BasePermission):
    message = "Administrator privileges are required."

    def has_permission(self, request, view) -> bool:
        return (
            is_active_authenticated_user(request.user)
            and getattr(request.user, "is_admin_role", False)
        )
