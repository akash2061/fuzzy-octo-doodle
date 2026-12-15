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
        report = ModerationService.create_report(
            reporter=request.user,
            **serializer.validated_data,
        )
        return Response(ReportSerializer(report).data, status=status.HTTP_201_CREATED)


class MyReportsListView(APIView):
    permission_classes = [IsActivePlayer]

    def get(self, request):
        reports = Report.objects.filter(reporter=request.user).select_related(
            "reporter", "reported_user", "reviewed_by"
        )
        return Response(ReportSerializer(reports, many=True).data, status=status.HTTP_200_OK)


class AdminReportListView(APIView):
    permission_classes = [IsPlatformAdmin]

    def get(self, request):
        status_filter = request.query_params.get("status")
        queryset = Report.objects.select_related("reporter", "reported_user", "reviewed_by")
        if status_filter:
            queryset = queryset.filter(status=status_filter.upper())
        return Response(ReportSerializer(queryset, many=True).data, status=status.HTTP_200_OK)


class AdminReportReviewView(APIView):
    permission_classes = [IsPlatformAdmin]

    def patch(self, request, report_id: int):
        serializer = ReviewReportSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        report = ModerationService.review_report(
            admin_user=request.user,
            report_id=report_id,
            **serializer.validated_data,
        )
        return Response(ReportSerializer(report).data, status=status.HTTP_200_OK)


class AdminUserListView(APIView):
    permission_classes = [IsPlatformAdmin]

    def get(self, request):
        query = request.query_params.get("query", "").strip()
        users = User.objects.all().order_by("-date_joined")
        if query:
            users = users.filter(username__icontains=query)
        return Response(UserProfileSerializer(users, many=True).data, status=status.HTTP_200_OK)


class AdminSuspendUserView(APIView):
    permission_classes = [IsPlatformAdmin]

    def post(self, request, user_id: int):
        user = ModerationService.suspend_user(admin_user=request.user, target_user_id=user_id)
        return Response(UserProfileSerializer(user).data, status=status.HTTP_200_OK)


class AdminRestoreUserView(APIView):
    permission_classes = [IsPlatformAdmin]

    def post(self, request, user_id: int):
        user = ModerationService.restore_user(target_user_id=user_id)
        return Response(UserProfileSerializer(user).data, status=status.HTTP_200_OK)
