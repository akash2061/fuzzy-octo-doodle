from django.urls import path

from .views import (
    AdminReportListView,
    AdminReportReviewView,
    AdminRestoreUserView,
    AdminSuspendUserView,
    AdminUserListView,
    MyReportsListView,
    ReportCreateView,
)

urlpatterns = [
    path("reports", ReportCreateView.as_view(), name="report-create"),
    path("reports/mine", MyReportsListView.as_view(), name="report-mine"),
    path("admin/reports", AdminReportListView.as_view(), name="admin-report-list"),
    path("admin/reports/<int:report_id>", AdminReportReviewView.as_view(), name="admin-report-review"),
    path("admin/users", AdminUserListView.as_view(), name="admin-user-list"),
    path("admin/users/<int:user_id>/suspend", AdminSuspendUserView.as_view(), name="admin-user-suspend"),
    path("admin/users/<int:user_id>/restore", AdminRestoreUserView.as_view(), name="admin-user-restore"),
]
