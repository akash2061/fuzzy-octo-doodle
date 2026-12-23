from django.urls import path

from config.constants import API_ROUTES, URL_NAMES

from .views import MatchmakingQueueView

urlpatterns = [
    path(
        API_ROUTES["MATCHMAKING_QUEUE"],
        MatchmakingQueueView.as_view(),
        name=URL_NAMES["MATCHMAKING_QUEUE"],
    ),
]
