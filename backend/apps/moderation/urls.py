from django.urls import path

from config.constants import API_ROUTES, URL_NAMES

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
    path(API_ROUTES["REPORT_CREATE"], ReportCreateView.as_view(), name=URL_NAMES["REPORT_CREATE"]),
    path(API_ROUTES["REPORT_MINE"], MyReportsListView.as_view(), name=URL_NAMES["REPORT_MINE"]),
    path(API_ROUTES["ADMIN_REPORTS"], AdminReportListView.as_view(), name=URL_NAMES["ADMIN_REPORTS"]),
    path(
        API_ROUTES["ADMIN_REPORT_REVIEW"],
        AdminReportReviewView.as_view(),
        name=URL_NAMES["ADMIN_REPORT_REVIEW"],
    ),
    path(API_ROUTES["ADMIN_USERS"], AdminUserListView.as_view(), name=URL_NAMES["ADMIN_USERS"]),
    path(
        API_ROUTES["ADMIN_USER_SUSPEND"],
        AdminSuspendUserView.as_view(),
        name=URL_NAMES["ADMIN_USER_SUSPEND"],
    ),
    path(
        API_ROUTES["ADMIN_USER_RESTORE"],
        AdminRestoreUserView.as_view(),
        name=URL_NAMES["ADMIN_USER_RESTORE"],
    ),
]
