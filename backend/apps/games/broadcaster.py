from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

from config.constants import GAME_GROUP_PREFIX, WS_OUTBOUND_EVENTS


def game_group_name(game_id: str) -> str:
    return f"{GAME_GROUP_PREFIX}{game_id}"


def broadcast_game_event(game_id: str, event_type: str, payload: dict) -> None:
    channel_layer = get_channel_layer()
    if channel_layer is None:
        return
    async_to_sync(channel_layer.group_send)(
        game_group_name(str(game_id)),
        {
            "type": "game_broadcast",
            "event": event_type,
            "payload": payload,
        },
    )


def broadcast_game_state(game_id: str, state_payload: dict) -> None:
    broadcast_game_event(game_id, WS_OUTBOUND_EVENTS["STATE"], state_payload)
