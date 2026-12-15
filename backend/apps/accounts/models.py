from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Platform user supporting Registered Player and Administrator roles."""

    class Role(models.TextChoices):
        PLAYER = "PLAYER", "Player"
        ADMIN = "ADMIN", "Administrator"

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        SUSPENDED = "SUSPENDED", "Suspended"

    email = models.EmailField(unique=True)
    role = models.CharField(
        max_length=16,
        choices=Role.choices,
        default=Role.PLAYER,
    )
    rating = models.IntegerField(default=1200)
    status = models.CharField(
        max_length=16,
        choices=Status.choices,
        default=Status.ACTIVE,
    )
    bio = models.TextField(blank=True, default="")
    avatar_url = models.URLField(blank=True, default="")
    country = models.CharField(max_length=64, blank=True, default="")
    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    class Meta:
        db_table = "users"
        indexes = [
            models.Index(fields=["rating"], name="idx_users_rating"),
            models.Index(fields=["status"], name="idx_users_status"),
            models.Index(fields=["role"], name="idx_users_role"),
        ]

    @property
    def is_suspended(self) -> bool:
        return self.status == self.Status.SUSPENDED

    @property
    def is_admin_role(self) -> bool:
        return self.role == self.Role.ADMIN or self.is_staff

    def __str__(self) -> str:
        return f"{self.username} ({self.rating})"
