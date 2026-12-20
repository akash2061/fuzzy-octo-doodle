from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import PROVISIONAL_ELO_RATING

User = get_user_model()

VALID_PASSWORD = "StrongPassword123!"


class AccountsAPITests(APITestCase):
    def setUp(self):
        self.register_url = reverse("auth-register")
        self.login_url = reverse("auth-login")
        self.profile_url = reverse("users-me")

    def test_register_creates_player_with_provisional_rating(self):
        register_response = self.client.post(
            self.register_url,
            {
                "username": "chess_player",
                "email": "player@example.com",
                "password": VALID_PASSWORD,
            },
            format="json",
        )
        self.assertEqual(register_response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(register_response.data["message"], "User registered successfully")

        created_user = User.objects.get(email="player@example.com")
        self.assertEqual(created_user.rating, PROVISIONAL_ELO_RATING)
        self.assertEqual(created_user.role, User.Role.PLAYER)
        self.assertEqual(created_user.status, User.Status.ACTIVE)
        self.assertNotEqual(created_user.password, VALID_PASSWORD)

    def test_duplicate_email_or_username_is_rejected(self):
        User.objects.create_user(
            username="existing",
            email="existing@example.com",
            password=VALID_PASSWORD,
        )
        duplicate_email_response = self.client.post(
            self.register_url,
            {"username": "other", "email": "existing@example.com", "password": VALID_PASSWORD},
            format="json",
        )
        self.assertEqual(duplicate_email_response.status_code, status.HTTP_400_BAD_REQUEST)

        duplicate_username_response = self.client.post(
            self.register_url,
            {"username": "existing", "email": "other@example.com", "password": VALID_PASSWORD},
            format="json",
        )
        self.assertEqual(duplicate_username_response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_and_profile_update(self):
        User.objects.create_user(
            username="alice",
            email="alice@example.com",
            password=VALID_PASSWORD,
        )
        login_response = self.client.post(
            self.login_url,
            {"email": "alice@example.com", "password": VALID_PASSWORD},
            format="json",
        )
        self.assertEqual(login_response.status_code, status.HTTP_200_OK)
        self.assertEqual(login_response.data["token_type"], "bearer")

        access_token = login_response.data["access_token"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")

        profile_response = self.client.get(self.profile_url)
        self.assertEqual(profile_response.status_code, status.HTTP_200_OK)
        self.assertEqual(profile_response.data["rating"], PROVISIONAL_ELO_RATING)

        update_response = self.client.patch(
            self.profile_url,
            {"bio": "Love Sicilian Defense", "country": "IN"},
            format="json",
        )
        self.assertEqual(update_response.status_code, status.HTTP_200_OK)
        self.assertEqual(update_response.data["bio"], "Love Sicilian Defense")
        self.assertEqual(update_response.data["country"], "IN")

    def test_suspended_user_cannot_login_or_use_existing_token(self):
        player = User.objects.create_user(
            username="bob",
            email="bob@example.com",
            password=VALID_PASSWORD,
        )
        login_response = self.client.post(
            self.login_url,
            {"email": "bob@example.com", "password": VALID_PASSWORD},
            format="json",
        )
        access_token = login_response.data["access_token"]

        player.status = User.Status.SUSPENDED
        player.save(update_fields=["status"])

        blocked_login_response = self.client.post(
            self.login_url,
            {"email": "bob@example.com", "password": VALID_PASSWORD},
            format="json",
        )
        self.assertEqual(blocked_login_response.status_code, status.HTTP_403_FORBIDDEN)

        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")
        blocked_profile_response = self.client.get(self.profile_url)
        self.assertEqual(blocked_profile_response.status_code, status.HTTP_401_UNAUTHORIZED)
