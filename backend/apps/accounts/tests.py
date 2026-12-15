from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()


class AccountsAPITests(APITestCase):
    def setUp(self):
        self.register_url = reverse("auth-register")
        self.login_url = reverse("auth-login")
        self.me_url = reverse("users-me")

    def test_register_creates_player_with_1200_rating(self):
        response = self.client.post(
            self.register_url,
            {
                "username": "chess_player",
                "email": "player@example.com",
                "password": "StrongPassword123!",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["message"], "User registered successfully")
        user = User.objects.get(email="player@example.com")
        self.assertEqual(user.rating, 1200)
        self.assertEqual(user.role, User.Role.PLAYER)
        self.assertEqual(user.status, User.Status.ACTIVE)
        self.assertNotEqual(user.password, "StrongPassword123!")

    def test_duplicate_email_or_username_rejected(self):
        User.objects.create_user(
            username="existing",
            email="existing@example.com",
            password="StrongPassword123!",
        )
        resp_email = self.client.post(
            self.register_url,
            {"username": "other", "email": "existing@example.com", "password": "StrongPassword123!"},
            format="json",
        )
        self.assertEqual(resp_email.status_code, status.HTTP_400_BAD_REQUEST)

        resp_user = self.client.post(
            self.register_url,
            {"username": "existing", "email": "other@example.com", "password": "StrongPassword123!"},
            format="json",
        )
        self.assertEqual(resp_user.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_and_profile_update(self):
        User.objects.create_user(
            username="alice",
            email="alice@example.com",
            password="StrongPassword123!",
        )
        login_resp = self.client.post(
            self.login_url,
            {"email": "alice@example.com", "password": "StrongPassword123!"},
            format="json",
        )
        self.assertEqual(login_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(login_resp.data["token_type"], "bearer")
        token = login_resp.data["access_token"]

        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        me_resp = self.client.get(self.me_url)
        self.assertEqual(me_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(me_resp.data["rating"], 1200)

        patch_resp = self.client.patch(
            self.me_url,
            {"bio": "Love Sicilian Defense", "country": "IN"},
            format="json",
        )
        self.assertEqual(patch_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(patch_resp.data["bio"], "Love Sicilian Defense")
        self.assertEqual(patch_resp.data["country"], "IN")

    def test_suspended_user_cannot_login_or_use_existing_token(self):
        user = User.objects.create_user(
            username="bob",
            email="bob@example.com",
            password="StrongPassword123!",
        )
        login_resp = self.client.post(
            self.login_url,
            {"email": "bob@example.com", "password": "StrongPassword123!"},
            format="json",
        )
        token = login_resp.data["access_token"]

        user.status = User.Status.SUSPENDED
        user.save(update_fields=["status"])

        # Cannot log in
        blocked_login = self.client.post(
            self.login_url,
            {"email": "bob@example.com", "password": "StrongPassword123!"},
            format="json",
        )
        self.assertEqual(blocked_login.status_code, status.HTTP_403_FORBIDDEN)

        # Existing token is rejected
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        blocked_me = self.client.get(self.me_url)
        self.assertEqual(blocked_me.status_code, status.HTTP_401_UNAUTHORIZED)
