import asyncio
import json

from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer

from config.constants import (
    MAX_WEBSOCKET_MESSAGE_BYTES,
    WS_CLOSE_FORBIDDEN,
    WS_CLOSE_NOT_FOUND,
    WS_CLOSE_UNAUTHORIZED,
    WS_INBOUND_EVENTS,
    WS_OUTBOUND_EVENTS,
)

from .broadcaster import game_group_name
from .exceptions import GameDomainError, GameNotFoundError, GamePermissionError
from .services import GameService, get_reconnect_timeout_seconds

_pending_forfeit_tasks: dict[tuple[str, int], asyncio.Task] = {}
_game_service = GameService()

DISCONNECT_FORFEIT_BUFFER_SECONDS = 0.5


def _cancel_pending_forfeit(game_id: str, user_id: int) -> None:
    task_key = (game_id, user_id)
    existing_task = _pending_forfeit_tasks.pop(task_key, None)
    if existing_task is not None and not existing_task.done():
        existing_task.cancel()


class GameConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user = self.scope.get("user")
        self.game_id = str(self.scope["url_route"]["kwargs"]["game_id"])
        self.group_name = game_group_name(self.game_id)
        self.is_joined = False

        if (
            self.user is None
            or not self.user.is_authenticated
            or not self.user.is_active
            or getattr(self.user, "is_suspended", False)
        ):
            await self.close(code=WS_CLOSE_UNAUTHORIZED)
            return

        try:
            state_payload, player_color, did_end = await self._connect_participant()
        except GameNotFoundError:
            await self.close(code=WS_CLOSE_NOT_FOUND)
            return
        except GamePermissionError:
            await self.close(code=WS_CLOSE_FORBIDDEN)
            return

        self.player_color = player_color
        _cancel_pending_forfeit(self.game_id, self.user.id)

        await self.channel_layer.group_add(self.group_name, self.channel_name)
        self.is_joined = True
        await self.accept()

        await self._send_event(WS_OUTBOUND_EVENTS["STATE"], state_payload)
        if did_end:
            await self._broadcast_event(WS_OUTBOUND_EVENTS["STATE"], state_payload)
        else:
            await self._broadcast_event(
                WS_OUTBOUND_EVENTS["PLAYER_STATUS"],
                {
                    "game_id": self.game_id,
                    "user_id": self.user.id,
                    "username": self.user.username,
                    "color": self.player_color,
                    "connected": True,
                },
            )

    async def disconnect(self, close_code):
        if not getattr(self, "is_joined", False):
            return

        await self.channel_layer.group_discard(self.group_name, self.channel_name)
        self.is_joined = False

        disconnected_game_state, should_schedule_forfeit = await self._mark_disconnected()
        if not should_schedule_forfeit:
            return

        await self._broadcast_event(
            WS_OUTBOUND_EVENTS["PLAYER_STATUS"],
            {
                "game_id": self.game_id,
                "user_id": self.user.id,
                "username": self.user.username,
                "color": self.player_color,
                "connected": False,
                "disconnected_at": (
                    disconnected_game_state["white_disconnected_at"]
                    if self.player_color == "WHITE"
                    else disconnected_game_state["black_disconnected_at"]
                ),
                "reconnect_timeout_seconds": disconnected_game_state["reconnect_timeout_seconds"],
            },
        )
        self._schedule_forfeit_check()

    async def receive(self, text_data=None, bytes_data=None):
        if text_data is None or len(text_data.encode("utf-8")) > MAX_WEBSOCKET_MESSAGE_BYTES:
            await self._send_error("Message payload exceeds maximum size.", code="payload_too_large")
            return

        try:
            message = json.loads(text_data)
        except json.JSONDecodeError:
            await self._send_error("Message must be valid JSON.", code="invalid_json")
            return

        if not isinstance(message, dict):
            await self._send_error("Message must be a JSON object.", code="invalid_message")
            return

        event_name = message.get("event")
        data = message.get("data") or {}
        if not isinstance(data, dict):
            await self._send_error("Event data must be a JSON object.", code="invalid_data")
            return

        try:
            await self._dispatch_event(event_name, data)
        except GameDomainError as error:
            await self._send_error(error.message, code=error.code)
            if error.code == "invalid_game_state":
                refreshed_state, _ = await self._get_current_state()
                await self._broadcast_event(WS_OUTBOUND_EVENTS["STATE"], refreshed_state)

    async def game_broadcast(self, event: dict):
        await self._send_event(event["event"], event["payload"])

    async def _dispatch_event(self, event_name: str | None, data: dict):
        if event_name in (WS_INBOUND_EVENTS["JOIN"], WS_INBOUND_EVENTS["RECONNECT"]):
            _cancel_pending_forfeit(self.game_id, self.user.id)
            state_payload, _, did_end = await self._connect_participant()
            await self._send_event(WS_OUTBOUND_EVENTS["STATE"], state_payload)
            if did_end:
                await self._broadcast_event(WS_OUTBOUND_EVENTS["STATE"], state_payload)
            else:
                await self._broadcast_event(
                    WS_OUTBOUND_EVENTS["PLAYER_STATUS"],
                    {
                        "game_id": self.game_id,
                        "user_id": self.user.id,
                        "username": self.user.username,
                        "color": self.player_color,
                        "connected": True,
                    },
                )
            return

        if event_name == WS_INBOUND_EVENTS["MOVE"]:
            state_payload = await self._apply_move(data)
            await self._broadcast_event(WS_OUTBOUND_EVENTS["STATE"], state_payload)
            return

        if event_name == WS_INBOUND_EVENTS["RESIGN"]:
            state_payload = await self._resign()
            await self._broadcast_event(WS_OUTBOUND_EVENTS["STATE"], state_payload)
            return

        if event_name == WS_INBOUND_EVENTS["DRAW"]:
            action = str(data.get("action", "")).strip()
            state_payload = await self._draw_action(action)
            await self._broadcast_event(WS_OUTBOUND_EVENTS["STATE"], state_payload)
            return

        if event_name == WS_INBOUND_EVENTS["CLOCK"]:
            state_payload, clock_payload, did_end = await self._check_clock()
            if did_end:
                await self._broadcast_event(WS_OUTBOUND_EVENTS["STATE"], state_payload)
            else:
                await self._send_event(WS_OUTBOUND_EVENTS["CLOCK"], clock_payload)
            return

        await self._send_error("Unsupported WebSocket event.", code="unsupported_event")

    def _schedule_forfeit_check(self) -> None:
        task_key = (self.game_id, self.user.id)
        _cancel_pending_forfeit(self.game_id, self.user.id)
        delay_seconds = get_reconnect_timeout_seconds() + DISCONNECT_FORFEIT_BUFFER_SECONDS
        group_name = self.group_name
        channel_layer = self.channel_layer
        game_id = self.game_id

        async def _forfeit_after_delay():
            try:
                await asyncio.sleep(delay_seconds)
                state_payload, did_end = await self._check_timeouts_for_game(game_id)
                if did_end:
                    await channel_layer.group_send(
                        group_name,
                        {
                            "type": "game_broadcast",
                            "event": WS_OUTBOUND_EVENTS["STATE"],
                            "payload": state_payload,
                        },
                    )
            except asyncio.CancelledError:
                return
            finally:
                _pending_forfeit_tasks.pop(task_key, None)

        _pending_forfeit_tasks[task_key] = asyncio.create_task(_forfeit_after_delay())

    async def _send_event(self, event_name: str, payload: dict) -> None:
        await self.send(text_data=json.dumps({"event": event_name, "data": payload}))

    async def _send_error(self, message: str, code: str = "error") -> None:
        await self._send_event(
            WS_OUTBOUND_EVENTS["ERROR"],
            {"message": message, "code": code},
        )

    async def _broadcast_event(self, event_name: str, payload: dict) -> None:
        await self.channel_layer.group_send(
            self.group_name,
            {
                "type": "game_broadcast",
                "event": event_name,
                "payload": payload,
            },
        )

    @database_sync_to_async
    def _connect_participant(self) -> tuple[dict, str, bool]:
        game, _ = _game_service.get_game_for_participant(self.game_id, self.user)
        player_color = game.get_player_color(self.user.id)
        updated_game, did_end = _game_service.mark_player_reconnected(
            game_id=self.game_id,
            user_id=self.user.id,
        )
        return _game_service.build_game_state_payload(updated_game), player_color, did_end

    @database_sync_to_async
    def _mark_disconnected(self) -> tuple[dict, bool]:
        updated_game = _game_service.mark_player_disconnected(
            game_id=self.game_id,
            user_id=self.user.id,
        )
        payload = _game_service.build_game_state_payload(updated_game)
        return payload, updated_game.status == updated_game.Status.ACTIVE

    @database_sync_to_async
    def _apply_move(self, data: dict) -> dict:
        expected_move_number = data.get("move_number")
        if expected_move_number is not None and not isinstance(expected_move_number, int):
            expected_move_number = None

        updated_game = _game_service.make_move(
            game_id=self.game_id,
            user=self.user,
            uci_move=data.get("uci"),
            from_square=data.get("from_square"),
            to_square=data.get("to_square"),
            promotion=data.get("promotion"),
            expected_move_number=expected_move_number,
        )
        return _game_service.build_game_state_payload(updated_game)

    @database_sync_to_async
    def _resign(self) -> dict:
        updated_game = _game_service.resign_game(game_id=self.game_id, user=self.user)
        return _game_service.build_game_state_payload(updated_game)

    @database_sync_to_async
    def _draw_action(self, action: str) -> dict:
        updated_game = _game_service.handle_draw_action(
            game_id=self.game_id,
            user=self.user,
            action=action,
        )
        return _game_service.build_game_state_payload(updated_game)

    @database_sync_to_async
    def _check_clock(self) -> tuple[dict, dict, bool]:
        game, did_end = _game_service.get_game_for_participant(self.game_id, self.user)
        state_payload = _game_service.build_game_state_payload(game)
        clock_payload = _game_service.build_clock_payload(game)
        return state_payload, clock_payload, did_end

    @database_sync_to_async
    def _get_current_state(self) -> tuple[dict, bool]:
        return _game_service.build_game_state_payload(
            _game_service.get_game_for_participant(self.game_id, self.user)[0]
        ), True

    @database_sync_to_async
    def _check_timeouts_for_game(self, game_id: str) -> tuple[dict, bool]:
        game, did_end = _game_service.check_game_timeouts(game_id)
        return _game_service.build_game_state_payload(game), did_end
