from django.urls import path

from config.constants import API_ROUTES, URL_NAMES

from .views import (
    AIDifficultyListView,
    AIGameDetailView,
    AIGameMoveView,
    AIGameResignView,
    CreateAIGameView,
    GuestAIMoveView,
)

urlpatterns = [
    path(
        API_ROUTES["AI_DIFFICULTIES"],
        AIDifficultyListView.as_view(),
        name=URL_NAMES["AI_DIFFICULTIES"],
    ),
    path(
        API_ROUTES["AI_GAMES_CREATE"],
        CreateAIGameView.as_view(),
        name=URL_NAMES["AI_GAMES_CREATE"],
    ),
    path(
        API_ROUTES["AI_GAMES_GUEST_MOVE"],
        GuestAIMoveView.as_view(),
        name=URL_NAMES["AI_GAMES_GUEST_MOVE"],
    ),
    path(
        API_ROUTES["AI_GAMES_DETAIL"],
        AIGameDetailView.as_view(),
        name=URL_NAMES["AI_GAMES_DETAIL"],
    ),
    path(
        API_ROUTES["AI_GAMES_MOVE"],
        AIGameMoveView.as_view(),
        name=URL_NAMES["AI_GAMES_MOVE"],
    ),
    path(
        API_ROUTES["AI_GAMES_RESIGN"],
        AIGameResignView.as_view(),
        name=URL_NAMES["AI_GAMES_RESIGN"],
    ),
]
