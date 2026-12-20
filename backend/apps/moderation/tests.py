from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Report

User = get_user_model()

VALID_PASSWORD = "StrongPassword123!"


class ModerationAPITests(APITestCase):
    def setUp(self):
        self.reporter = User.objects.create_user(
            username="reporter",
            email="reporter@example.com",
            password=VALID_PASSWORD,
        )
        self.offender = User.objects.create_user(
            username="offender",
            email="offender@example.com",
            password=VALID_PASSWORD,
        )
        self.administrator = User.objects.create_user(
            username="admin_mod",
            email="admin@example.com",
            password=VALID_PASSWORD,
            role=User.Role.ADMIN,
        )

    def test_report_review_suspend_and_restore_flow(self):
        self.client.force_authenticate(user=self.reporter)
        create_report_response = self.client.post(
            reverse("report-create"),
            {
                "reported_user_id": self.offender.id,
                "reason": "Abusive chat during game",
                "message_content": "rude message",
            },
            format="json",
        )
        self.assertEqual(create_report_response.status_code, status.HTTP_201_CREATED)
        report_id = create_report_response.data["id"]

        forbidden_response = self.client.get(reverse("admin-report-list"))
        self.assertEqual(forbidden_response.status_code, status.HTTP_403_FORBIDDEN)

        self.client.force_authenticate(user=self.administrator)
        report_list_response = self.client.get(reverse("admin-report-list"))
        self.assertEqual(report_list_response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(report_list_response.data), 1)

        review_response = self.client.patch(
            reverse("admin-report-review", kwargs={"report_id": report_id}),
            {"status": Report.Status.ACTION_TAKEN, "resolution_note": "Suspended user"},
            format="json",
        )
        self.assertEqual(review_response.status_code, status.HTTP_200_OK)
        self.assertEqual(review_response.data["status"], Report.Status.ACTION_TAKEN)

        suspend_response = self.client.post(
            reverse("admin-user-suspend", kwargs={"user_id": self.offender.id})
        )
        self.assertEqual(suspend_response.status_code, status.HTTP_200_OK)
        self.offender.refresh_from_db()
        self.assertEqual(self.offender.status, User.Status.SUSPENDED)

        self.client.force_authenticate(user=None)
        suspended_login_response = self.client.post(
            reverse("auth-login"),
            {"email": "offender@example.com", "password": VALID_PASSWORD},
            format="json",
        )
        self.assertEqual(suspended_login_response.status_code, status.HTTP_403_FORBIDDEN)

        self.client.force_authenticate(user=self.administrator)
        restore_response = self.client.post(
            reverse("admin-user-restore", kwargs={"user_id": self.offender.id})
        )
        self.assertEqual(restore_response.status_code, status.HTTP_200_OK)

        self.client.force_authenticate(user=None)
        restored_login_response = self.client.post(
            reverse("auth-login"),
            {"email": "offender@example.com", "password": VALID_PASSWORD},
            format="json",
        )
        self.assertEqual(restored_login_response.status_code, status.HTTP_200_OK)

    def test_cannot_report_self(self):
        self.client.force_authenticate(user=self.reporter)
        self_report_response = self.client.post(
            reverse("report-create"),
            {"reported_user_id": self.reporter.id, "reason": "Self report"},
            format="json",
        )
        self.assertEqual(self_report_response.status_code, status.HTTP_400_BAD_REQUEST)
