from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework.exceptions import AuthenticationFailed, PermissionDenied, ValidationError
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()


class AccountService:
    """Business logic for registration, authentication, and profile management."""

    @staticmethod
    def register_user(*, username: str, email: str, password: str) -> User:
        normalized_email = email.strip().lower()
        normalized_username = username.strip()

        if User.objects.filter(email__iexact=normalized_email).exists():
            raise ValidationError({"email": "A user with this email already exists."})
        if User.objects.filter(username__iexact=normalized_username).exists():
            raise ValidationError({"username": "A user with this username already exists."})

        try:
            validate_password(password)
        except DjangoValidationError as exc:
            raise ValidationError({"password": list(exc.messages)})

        return User.objects.create_user(
            username=normalized_username,
            email=normalized_email,
            password=password,
            role=User.Role.PLAYER,
            rating=1200,
            status=User.Status.ACTIVE,
        )

    @staticmethod
    def authenticate_user(*, email: str, password: str) -> dict:
        normalized_email = email.strip().lower()
        try:
            user = User.objects.get(email__iexact=normalized_email)
        except User.DoesNotExist:
            raise AuthenticationFailed("Invalid email or password.")

        if not user.check_password(password):
            raise AuthenticationFailed("Invalid email or password.")

        if user.is_suspended or not user.is_active:
            raise PermissionDenied("Account is suspended.")

        refresh = RefreshToken.for_user(user)
        return {
            "access_token": str(refresh.access_token),
            "refresh_token": str(refresh),
            "token_type": "bearer",
            "user": user,
        }

    @staticmethod
    def update_profile(user: User, data: dict) -> User:
        username = data.get("username")
        if username is not None:
            cleaned_username = username.strip()
            if (
                User.objects.filter(username__iexact=cleaned_username)
                .exclude(pk=user.pk)
                .exists()
            ):
                raise ValidationError({"username": "This username is already taken."})
            user.username = cleaned_username

        for field in ("bio", "avatar_url", "country"):
            if field in data:
                setattr(user, field, data[field])

        user.save(update_fields=["username", "bio", "avatar_url", "country", "updated_at"])
        return user

    @staticmethod
    def change_password(user: User, *, current_password: str, new_password: str) -> None:
        if not user.check_password(current_password):
            raise ValidationError({"current_password": "Current password is incorrect."})

        try:
            validate_password(new_password, user=user)
        except DjangoValidationError as exc:
            raise ValidationError({"new_password": list(exc.messages)})

        user.set_password(new_password)
        user.save(update_fields=["password", "updated_at"])
