from django.urls import re_path

from config.constants import WS_GAMES_ROUTE

from .consumers import GameConsumer

websocket_urlpatterns = [
    re_path(WS_GAMES_ROUTE, GameConsumer.as_asgi()),
]
