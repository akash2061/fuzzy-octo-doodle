from django.urls import path

from config.constants import API_ROUTES, URL_NAMES

from .views import LeaderboardView, MyStatisticsView, PlayerRatingView

urlpatterns = [
    path(
        API_ROUTES["USERS_ME_STATISTICS"],
        MyStatisticsView.as_view(),
        name=URL_NAMES["USERS_ME_STATISTICS"],
    ),
    path(
        API_ROUTES["LEADERBOARD"],
        LeaderboardView.as_view(),
        name=URL_NAMES["LEADERBOARD"],
    ),
    path(
        API_ROUTES["PLAYER_RATING"],
        PlayerRatingView.as_view(),
        name=URL_NAMES["PLAYER_RATING"],
    ),
]
