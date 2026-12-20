import os

from channels.routing import ProtocolTypeRouter, URLRouter
from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

django_http_application = get_asgi_application()

from apps.games.routing import websocket_urlpatterns
from apps.games.ws_auth import JWTWebSocketAuthMiddleware

application = ProtocolTypeRouter(
    {
        "http": django_http_application,
        "websocket": JWTWebSocketAuthMiddleware(URLRouter(websocket_urlpatterns)),
    }
)
