from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Report

User = get_user_model()


class ModerationAPITests(APITestCase):
    def setUp(self):
        self.player1 = User.objects.create_user(
            username="reporter",
            email="reporter@example.com",
            password="StrongPassword123!",
        )
        self.player2 = User.objects.create_user(
            username="offender",
            email="offender@example.com",
            password="StrongPassword123!",
        )
        self.admin = User.objects.create_user(
            username="admin_mod",
            email="admin@example.com",
            password="StrongPassword123!",
            role=User.Role.ADMIN,
        )

    def test_report_review_suspend_and_restore_flow(self):
        # Player 1 reports Player 2
        self.client.force_authenticate(user=self.player1)
        create_resp = self.client.post(
            reverse("report-create"),
            {
                "reported_user_id": self.player2.id,
                "reason": "Abusive chat during game",
                "message_content": "rude message",
            },
            format="json",
        )
        self.assertEqual(create_resp.status_code, status.HTTP_201_CREATED)
        report_id = create_resp.data["id"]

        # Regular player cannot access admin reports
        forbidden_resp = self.client.get(reverse("admin-report-list"))
        self.assertEqual(forbidden_resp.status_code, status.HTTP_403_FORBIDDEN)

        # Admin views report, marks action taken, and suspends offender
        self.client.force_authenticate(user=self.admin)
        list_resp = self.client.get(reverse("admin-report-list"))
        self.assertEqual(list_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(list_resp.data), 1)

        review_resp = self.client.patch(
            reverse("admin-report-review", kwargs={"report_id": report_id}),
            {"status": Report.Status.ACTION_TAKEN, "resolution_note": "Suspended user"},
            format="json",
        )
        self.assertEqual(review_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(review_resp.data["status"], Report.Status.ACTION_TAKEN)

        suspend_resp = self.client.post(
            reverse("admin-user-suspend", kwargs={"user_id": self.player2.id})
        )
        self.assertEqual(suspend_resp.status_code, status.HTTP_200_OK)
        self.player2.refresh_from_db()
        self.assertEqual(self.player2.status, User.Status.SUSPENDED)

        # Suspended user cannot log in
        self.client.force_authenticate(user=None)
        login_resp = self.client.post(
            reverse("auth-login"),
            {"email": "offender@example.com", "password": "StrongPassword123!"},
            format="json",
        )
        self.assertEqual(login_resp.status_code, status.HTTP_403_FORBIDDEN)

        # Admin restores user, and they can log in again
        self.client.force_authenticate(user=self.admin)
        restore_resp = self.client.post(
            reverse("admin-user-restore", kwargs={"user_id": self.player2.id})
        )
        self.assertEqual(restore_resp.status_code, status.HTTP_200_OK)

        self.client.force_authenticate(user=None)
        login_ok = self.client.post(
            reverse("auth-login"),
            {"email": "offender@example.com", "password": "StrongPassword123!"},
            format="json",
        )
        self.assertEqual(login_ok.status_code, status.HTTP_200_OK)

    def test_cannot_report_self(self):
        self.client.force_authenticate(user=self.player1)
        resp = self.client.post(
            reverse("report-create"),
            {"reported_user_id": self.player1.id, "reason": "Self report"},
            format="json",
        )
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
