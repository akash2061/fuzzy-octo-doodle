from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsActivePlayer, IsPlatformAdmin
from apps.accounts.serializers import UserProfileSerializer

from .models import Report
from .serializers import CreateReportSerializer, ReportSerializer, ReviewReportSerializer
from .services import ModerationService

User = get_user_model()


class ReportCreateView(APIView):
    permission_classes = [IsActivePlayer]

    def post(self, request):
        serializer = CreateReportSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        created_report = ModerationService.create_report(
            reporter=request.user,
            **serializer.validated_data,
        )
        return Response(ReportSerializer(created_report).data, status=status.HTTP_201_CREATED)


class MyReportsListView(APIView):
    permission_classes = [IsActivePlayer]

    def get(self, request):
        filed_reports = Report.objects.filter(reporter=request.user).select_related(
            "reporter",
            "reported_user",
            "reviewed_by",
        )
        return Response(ReportSerializer(filed_reports, many=True).data, status=status.HTTP_200_OK)


class AdminReportListView(APIView):
    permission_classes = [IsPlatformAdmin]

    def get(self, request):
        status_filter = request.query_params.get("status")
        reports_queryset = Report.objects.select_related(
            "reporter",
            "reported_user",
            "reviewed_by",
        )
        if status_filter:
            reports_queryset = reports_queryset.filter(status=status_filter.upper())
        return Response(
            ReportSerializer(reports_queryset, many=True).data,
            status=status.HTTP_200_OK,
        )


class AdminReportReviewView(APIView):
    permission_classes = [IsPlatformAdmin]

    def patch(self, request, report_id: int):
        serializer = ReviewReportSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        reviewed_report = ModerationService.review_report(
            admin_user=request.user,
            report_id=report_id,
            **serializer.validated_data,
        )
        return Response(ReportSerializer(reviewed_report).data, status=status.HTTP_200_OK)


class AdminUserListView(APIView):
    permission_classes = [IsPlatformAdmin]

    def get(self, request):
        username_query = request.query_params.get("query", "").strip()
        users_queryset = User.objects.all().order_by("-date_joined")
        if username_query:
            users_queryset = users_queryset.filter(username__icontains=username_query)
        return Response(
            UserProfileSerializer(users_queryset, many=True).data,
            status=status.HTTP_200_OK,
        )


class AdminSuspendUserView(APIView):
    permission_classes = [IsPlatformAdmin]

    def post(self, request, user_id: int):
        suspended_user = ModerationService.suspend_user(
            admin_user=request.user,
            target_user_id=user_id,
        )
        return Response(UserProfileSerializer(suspended_user).data, status=status.HTTP_200_OK)


class AdminRestoreUserView(APIView):
    permission_classes = [IsPlatformAdmin]

    def post(self, request, user_id: int):
        restored_user = ModerationService.restore_user(target_user_id=user_id)
        return Response(UserProfileSerializer(restored_user).data, status=status.HTTP_200_OK)
