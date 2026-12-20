from django.urls import path

from config.constants import API_ROUTES, URL_NAMES

from .views import (
    ActiveGamesListView,
    CheckGameTimeoutView,
    CreateGameView,
    DrawActionView,
    GameDetailView,
    JoinGameView,
    ResignGameView,
    TimeControlPresetListView,
)

urlpatterns = [
    path(
        API_ROUTES["GAMES_TIME_CONTROLS"],
        TimeControlPresetListView.as_view(),
        name=URL_NAMES["GAMES_TIME_CONTROLS"],
    ),
    path(
        API_ROUTES["GAMES_ACTIVE"],
        ActiveGamesListView.as_view(),
        name=URL_NAMES["GAMES_ACTIVE"],
    ),
    path(
        API_ROUTES["GAMES_LIST_CREATE"],
        CreateGameView.as_view(),
        name=URL_NAMES["GAMES_LIST_CREATE"],
    ),
    path(
        API_ROUTES["GAMES_JOIN"],
        JoinGameView.as_view(),
        name=URL_NAMES["GAMES_JOIN"],
    ),
    path(
        API_ROUTES["GAMES_DETAIL"],
        GameDetailView.as_view(),
        name=URL_NAMES["GAMES_DETAIL"],
    ),
    path(
        API_ROUTES["GAMES_RESIGN"],
        ResignGameView.as_view(),
        name=URL_NAMES["GAMES_RESIGN"],
    ),
    path(
        API_ROUTES["GAMES_DRAW"],
        DrawActionView.as_view(),
        name=URL_NAMES["GAMES_DRAW"],
    ),
    path(
        API_ROUTES["GAMES_TIMEOUT"],
        CheckGameTimeoutView.as_view(),
        name=URL_NAMES["GAMES_TIMEOUT"],
    ),
]
