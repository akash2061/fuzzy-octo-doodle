from datetime import timedelta

import chess
from asgiref.sync import sync_to_async
from channels.routing import URLRouter
from channels.testing import WebsocketCommunicator
from django.contrib.auth import get_user_model
from django.test import TestCase, TransactionTestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from config.constants import (
    MAX_WEBSOCKET_MESSAGE_BYTES,
    WS_CLOSE_FORBIDDEN,
    WS_CLOSE_UNAUTHORIZED,
    WS_INBOUND_EVENTS,
    WS_OUTBOUND_EVENTS,
)

from .clocks import (
    CATEGORY_BLITZ,
    CATEGORY_BULLET,
    CATEGORY_CLASSICAL,
    CATEGORY_RAPID,
    classify_time_control,
)
from .consumers import _pending_forfeit_tasks
from .engine import (
    OUTCOME_BLACK_WIN,
    OUTCOME_DRAW,
    OUTCOME_WHITE_WIN,
    TERMINATION_CHECKMATE,
    TERMINATION_FIFTY_MOVE,
    TERMINATION_INSUFFICIENT_MATERIAL,
    TERMINATION_REPETITION,
    TERMINATION_STALEMATE,
    ChessRulesEngine,
)
from .exceptions import InvalidGameStateError, InvalidMoveError, StaleMoveError
from .models import Game, Move
from .routing import websocket_urlpatterns
from .services import GameService
from .ws_auth import JWTWebSocketAuthMiddleware

User = get_user_model()
VALID_PASSWORD = "StrongPassword123!"


def _make_access_token(user) -> str:
    return str(RefreshToken.for_user(user).access_token)


class ChessRulesEngineTests(TestCase):
    def setUp(self):
        self.engine = ChessRulesEngine()

    def test_castling_and_en_passant_rules(self):
        castling_fen = "r3k2r/pppppppp/8/8/8/8/PPPPPPPP/R3K2R w KQkq - 0 1"
        kingside = self.engine.apply_move(castling_fen, "e1g1")
        self.assertEqual(kingside.san, "O-O")
        queenside = self.engine.apply_move(castling_fen, "e1c1")
        self.assertEqual(queenside.san, "O-O-O")

        castling_through_check_fen = "4k3/8/8/8/8/5r2/8/R3K2R w KQ - 0 1"
        with self.assertRaises(InvalidMoveError):
            self.engine.apply_move(castling_through_check_fen, "e1g1")

        en_passant_fen = "rnbqkbnr/ppp1pppp/8/3pP3/8/8/PPPP1PPP/RNBQKBNR w KQkq d6 0 3"
        en_passant_result = self.engine.apply_move(en_passant_fen, "e5d6")
        self.assertEqual(en_passant_result.san, "exd6")
        self.assertIsNone(chess.Board(en_passant_result.fen_after).piece_at(chess.D5))

    def test_all_promotion_choices(self):
        promotion_fen = "7k/P7/8/8/8/8/8/4K3 w - - 0 1"
        for promotion_piece in ("q", "r", "b", "n"):
            result = self.engine.apply_move(promotion_fen, f"a7a8{promotion_piece}")
            self.assertIn(promotion_piece.upper(), result.san)

    def test_check_safety_and_malformed_move_rejected(self):
        pinned_fen = "4k3/8/8/8/8/8/4r3/4K2R w - - 0 1"
        with self.assertRaises(InvalidMoveError):
            self.engine.apply_move(pinned_fen, "h1h2")

        with self.assertRaises(InvalidMoveError):
            self.engine.apply_move(self.engine.starting_fen(), "invalid")

    def test_checkmate_stalemate_insufficient_material_repetition_and_fifty_move(self):
        board = chess.Board()
        fools_mate_moves = ("f2f3", "e7e5", "g2g4", "d8h4")
        history = []
        evaluation = None
        for uci in fools_mate_moves:
            evaluation = self.engine.apply_move(board.fen(), uci, history)
            board.push_uci(uci)
            history.append(uci)
        self.assertEqual(evaluation.outcome, OUTCOME_BLACK_WIN)
        self.assertEqual(evaluation.termination, TERMINATION_CHECKMATE)

        stalemate_fen = "7k/5Q2/6K1/8/8/8/8/8 b - - 0 1"
        stalemate_board = chess.Board("7k/5Q2/8/6K1/8/8/8/8 w - - 0 1")
        stalemate_eval = self.engine.apply_move(stalemate_board.fen(), "g5g6")
        self.assertEqual(stalemate_eval.outcome, OUTCOME_DRAW)
        self.assertEqual(stalemate_eval.termination, TERMINATION_STALEMATE)
        self.assertTrue(chess.Board(stalemate_fen).is_stalemate())

        insufficient_board = chess.Board("4k3/8/8/8/8/8/4n3/4K3 w - - 0 1")
        insufficient_eval = self.engine.apply_move(insufficient_board.fen(), "e1e2")
        self.assertEqual(insufficient_eval.outcome, OUTCOME_DRAW)
        self.assertEqual(insufficient_eval.termination, TERMINATION_INSUFFICIENT_MATERIAL)

        repetition_moves = (
            "g1f3",
            "g8f6",
            "f3g1",
            "f6g8",
            "g1f3",
            "g8f6",
            "f3g1",
            "f6g8",
        )
        repetition_board = chess.Board()
        repetition_history = []
        repetition_evaluation = None
        for uci in repetition_moves:
            repetition_evaluation = self.engine.apply_move(
                repetition_board.fen(),
                uci,
                repetition_history,
            )
            repetition_board.push_uci(uci)
            repetition_history.append(uci)
        self.assertEqual(repetition_evaluation.outcome, OUTCOME_DRAW)
        self.assertEqual(repetition_evaluation.termination, TERMINATION_REPETITION)

        fifty_move_fen = "4k3/8/8/8/8/8/8/R3K3 w - - 99 60"
        fifty_move_evaluation = self.engine.apply_move(fifty_move_fen, "a1a2")
        self.assertEqual(fifty_move_evaluation.outcome, OUTCOME_DRAW)
        self.assertEqual(fifty_move_evaluation.termination, TERMINATION_FIFTY_MOVE)

    def test_pgn_export_contains_moves_and_result(self):
        pgn_text = self.engine.build_pgn(
            move_history_uci=("e2e4", "e7e5", "g1f3"),
            white_name="Alice",
            black_name="Bob",
            outcome=OUTCOME_WHITE_WIN,
            date_str="2026.12.20",
        )
        self.assertIn('[White "Alice"]', pgn_text)
        self.assertIn('[Black "Bob"]', pgn_text)
        self.assertIn('[Result "1-0"]', pgn_text)
        self.assertIn("1. e4 e5 2. Nf3", pgn_text)


class ClockAndReconnectBoundaryTests(TestCase):
    def setUp(self):
        self.service = GameService()
        self.white = User.objects.create_user(
            username="white_player",
            email="white@example.com",
            password=VALID_PASSWORD,
            rating=1200,
        )
        self.black = User.objects.create_user(
            username="black_player",
            email="black@example.com",
            password=VALID_PASSWORD,
            rating=1200,
        )

    def test_time_control_categories(self):
        self.assertEqual(classify_time_control(60, 0), CATEGORY_BULLET)
        self.assertEqual(classify_time_control(120, 1), CATEGORY_BULLET)
        self.assertEqual(classify_time_control(180, 2), CATEGORY_BLITZ)
        self.assertEqual(classify_time_control(600, 5), CATEGORY_RAPID)
        self.assertEqual(classify_time_control(1800, 0), CATEGORY_CLASSICAL)

    def test_blitz_increment_and_timeout_loss(self):
        base_time = timezone.now()
        game = self.service.create_game(
            creator=self.white,
            game_mode=Game.Mode.PRIVATE,
            initial_seconds=180,
            increment_seconds=2,
        )
        self.assertEqual(game.time_control_category, CATEGORY_BLITZ)

        game = self.service.join_game_by_code(
            joining_user=self.black,
            room_code=game.room_code,
            current_time=base_time,
        )
        after_white_move = self.service.make_move(
            game_id=game.id,
            user=self.white,
            uci_move="e2e4",
            current_time=base_time + timedelta(seconds=10),
        )
        self.assertEqual(after_white_move.white_time_remaining_ms, 172000)
        self.assertEqual(after_white_move.black_time_remaining_ms, 180000)

        timed_out_game, did_end = self.service.check_game_timeouts(
            after_white_move.id,
            current_time=base_time + timedelta(seconds=190),
        )
        self.assertTrue(did_end)
        self.assertEqual(timed_out_game.status, Game.Status.COMPLETED)
        self.assertEqual(timed_out_game.termination, Game.Termination.TIMEOUT)
        self.assertEqual(timed_out_game.result, Game.Result.WHITE_WIN)
        self.assertEqual(timed_out_game.winner_id, self.white.id)

    def test_reconnect_boundary_59_60_61_seconds(self):
        base_time = timezone.now()
        game = self.service.create_game(
            creator=self.white,
            game_mode=Game.Mode.PRIVATE,
            initial_seconds=600,
            increment_seconds=0,
        )
        game = self.service.join_game_by_code(
            joining_user=self.black,
            room_code=game.room_code,
            current_time=base_time,
        )
        game = self.service.mark_player_disconnected(
            game_id=game.id,
            user_id=self.white.id,
            disconnected_at=base_time,
        )

        at_59, ended_59 = self.service.mark_player_reconnected(
            game_id=game.id,
            user_id=self.white.id,
            current_time=base_time + timedelta(seconds=59),
        )
        self.assertFalse(ended_59)
        self.assertEqual(at_59.status, Game.Status.ACTIVE)
        self.assertIsNone(at_59.white_disconnected_at)

        self.service.mark_player_disconnected(
            game_id=game.id,
            user_id=self.white.id,
            disconnected_at=base_time,
        )
        at_60, ended_60 = self.service.mark_player_reconnected(
            game_id=game.id,
            user_id=self.white.id,
            current_time=base_time + timedelta(seconds=60),
        )
        self.assertFalse(ended_60)
        self.assertEqual(at_60.status, Game.Status.ACTIVE)

        self.service.mark_player_disconnected(
            game_id=game.id,
            user_id=self.white.id,
            disconnected_at=base_time,
        )
        at_61, ended_61 = self.service.mark_player_reconnected(
            game_id=game.id,
            user_id=self.white.id,
            current_time=base_time + timedelta(seconds=61),
        )
        self.assertTrue(ended_61)
        self.assertEqual(at_61.status, Game.Status.COMPLETED)
        self.assertEqual(at_61.termination, Game.Termination.ABANDONMENT)
        self.assertEqual(at_61.result, Game.Result.BLACK_WIN)
        self.assertEqual(at_61.winner_id, self.black.id)

    def test_stale_move_rejected(self):
        base_time = timezone.now()
        game = self.service.create_game(creator=self.white, initial_seconds=300, increment_seconds=0)
        game = self.service.join_game_by_code(
            joining_user=self.black,
            room_code=game.room_code,
            current_time=base_time,
        )
        self.service.make_move(
            game_id=game.id,
            user=self.white,
            uci_move="e2e4",
            expected_move_number=0,
            current_time=base_time + timedelta(seconds=1),
        )
        with self.assertRaises(StaleMoveError):
            self.service.make_move(
                game_id=game.id,
                user=self.black,
                uci_move="e7e5",
                expected_move_number=0,
                current_time=base_time + timedelta(seconds=2),
            )
        self.assertEqual(Move.objects.filter(game=game).count(), 1)

    def test_move_rejected_after_timeout(self):
        base_time = timezone.now()
        game = self.service.create_game(creator=self.white, initial_seconds=30, increment_seconds=0)
        game = self.service.join_game_by_code(
            joining_user=self.black,
            room_code=game.room_code,
            current_time=base_time,
        )
        with self.assertRaises(InvalidGameStateError):
            self.service.make_move(
                game_id=game.id,
                user=self.white,
                uci_move="e2e4",
                current_time=base_time + timedelta(seconds=31),
            )
        game.refresh_from_db()
        self.assertEqual(game.status, Game.Status.COMPLETED)
        self.assertEqual(game.termination, Game.Termination.TIMEOUT)


class GamesRESTAPITests(APITestCase):
    def setUp(self):
        self.white = User.objects.create_user(
            username="alice_api",
            email="alice_api@example.com",
            password=VALID_PASSWORD,
            rating=1200,
        )
        self.black = User.objects.create_user(
            username="bob_api",
            email="bob_api@example.com",
            password=VALID_PASSWORD,
            rating=1900,
        )
        self.outsider = User.objects.create_user(
            username="charlie_api",
            email="charlie_api@example.com",
            password=VALID_PASSWORD,
        )

    def test_private_room_create_join_ignores_rating_and_enforces_permissions(self):
        self.client.force_authenticate(user=self.white)
        create_response = self.client.post(
            reverse("games-create"),
            {
                "game_mode": Game.Mode.PRIVATE,
                "time_control": {"initial_seconds": 600, "increment_seconds": 5},
            },
            format="json",
        )
        self.assertEqual(create_response.status_code, status.HTTP_201_CREATED)
        game_id = create_response.data["game_id"]
        room_code = create_response.data["room_code"]
        self.assertEqual(create_response.data["status"], Game.Status.WAITING)

        self_join_response = self.client.post(
            reverse("games-join"),
            {"room_code": room_code},
            format="json",
        )
        self.assertEqual(self_join_response.status_code, status.HTTP_400_BAD_REQUEST)

        self.client.force_authenticate(user=self.black)
        join_response = self.client.post(
            reverse("games-join"),
            {"room_code": room_code.lower()},
            format="json",
        )
        self.assertEqual(join_response.status_code, status.HTTP_200_OK)
        self.assertEqual(join_response.data["status"], Game.Status.ACTIVE)

        self.client.force_authenticate(user=self.outsider)
        outsider_response = self.client.get(reverse("games-detail", kwargs={"game_id": game_id}))
        self.assertEqual(outsider_response.status_code, status.HTTP_403_FORBIDDEN)

        self.client.force_authenticate(user=self.white)
        active_response = self.client.get(reverse("games-active"))
        self.assertEqual(active_response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(active_response.data), 1)

    def test_draw_offer_decline_accept_and_resign(self):
        self.client.force_authenticate(user=self.white)
        created = self.client.post(reverse("games-create"), {}, format="json")
        game_id = created.data["game_id"]
        room_code = created.data["room_code"]

        self.client.force_authenticate(user=self.black)
        self.client.post(reverse("games-join"), {"room_code": room_code}, format="json")

        draw_offer_response = self.client.post(
            reverse("games-draw", kwargs={"game_id": game_id}),
            {"action": "OFFER"},
            format="json",
        )
        self.assertEqual(draw_offer_response.status_code, status.HTTP_200_OK)
        self.assertEqual(draw_offer_response.data["draw_offered_by_id"], self.black.id)

        self.client.force_authenticate(user=self.white)
        draw_decline_response = self.client.post(
            reverse("games-draw", kwargs={"game_id": game_id}),
            {"action": "DECLINE"},
            format="json",
        )
        self.assertEqual(draw_decline_response.status_code, status.HTTP_200_OK)
        self.assertIsNone(draw_decline_response.data["draw_offered_by_id"])

        self.client.post(
            reverse("games-draw", kwargs={"game_id": game_id}),
            {"action": "OFFER"},
            format="json",
        )
        self.client.force_authenticate(user=self.black)
        draw_accept_response = self.client.post(
            reverse("games-draw", kwargs={"game_id": game_id}),
            {"action": "ACCEPT"},
            format="json",
        )
        self.assertEqual(draw_accept_response.status_code, status.HTTP_200_OK)
        self.assertEqual(draw_accept_response.data["status"], Game.Status.COMPLETED)
        self.assertEqual(draw_accept_response.data["result"], Game.Result.DRAW)
        self.assertEqual(draw_accept_response.data["termination"], Game.Termination.DRAW_AGREEMENT)

        self.client.force_authenticate(user=self.white)
        second_created = self.client.post(reverse("games-create"), {}, format="json")
        second_id = second_created.data["game_id"]
        second_code = second_created.data["room_code"]
        self.client.force_authenticate(user=self.black)
        self.client.post(reverse("games-join"), {"room_code": second_code}, format="json")

        resign_response = self.client.post(reverse("games-resign", kwargs={"game_id": second_id}))
        self.assertEqual(resign_response.status_code, status.HTTP_200_OK)
        self.assertEqual(resign_response.data["result"], Game.Result.WHITE_WIN)
        self.assertEqual(resign_response.data["termination"], Game.Termination.RESIGNATION)

    def test_match_history_shareable_record_and_pgn_export(self):
        self.client.force_authenticate(user=self.white)
        created = self.client.post(reverse("games-create"), {}, format="json")
        game_id = created.data["game_id"]
        room_code = created.data["room_code"]

        self.client.force_authenticate(user=self.black)
        self.client.post(reverse("games-join"), {"room_code": room_code}, format="json")

        self.client.force_authenticate(user=self.outsider)
        active_record_forbidden = self.client.get(reverse("games-record", kwargs={"game_id": game_id}))
        self.assertEqual(active_record_forbidden.status_code, status.HTTP_403_FORBIDDEN)

        service = GameService()
        service.make_move(game_id=game_id, user=self.white, uci_move="e2e4")
        service.make_move(game_id=game_id, user=self.black, uci_move="e7e5")
        service.resign_game(game_id=game_id, user=self.black)

        self.client.force_authenticate(user=self.white)
        history_response = self.client.get(reverse("users-me-games"))
        self.assertEqual(history_response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(history_response.data), 1)
        self.assertEqual(history_response.data[0]["personal_result"], "WIN")

        self.client.force_authenticate(user=None)
        public_record_response = self.client.get(reverse("games-record", kwargs={"game_id": game_id}))
        self.assertEqual(public_record_response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(public_record_response.data["moves"]), 2)

        pgn_response = self.client.get(reverse("games-export-pgn", kwargs={"game_id": game_id}))
        self.assertEqual(pgn_response.status_code, status.HTTP_200_OK)
        self.assertEqual(pgn_response["Content-Type"], "application/x-chess-pgn")
        self.assertIn("1. e4 e5", pgn_response.content.decode("utf-8"))


class GameWebSocketTests(TransactionTestCase):
    def setUp(self):
        self.application = JWTWebSocketAuthMiddleware(URLRouter(websocket_urlpatterns))
        self.service = GameService()
        self.white = User.objects.create_user(
            username="ws_white",
            email="ws_white@example.com",
            password=VALID_PASSWORD,
        )
        self.black = User.objects.create_user(
            username="ws_black",
            email="ws_black@example.com",
            password=VALID_PASSWORD,
        )
        self.outsider = User.objects.create_user(
            username="ws_outsider",
            email="ws_outsider@example.com",
            password=VALID_PASSWORD,
        )
        self.game = self.service.create_game(creator=self.white, initial_seconds=300, increment_seconds=2)
        self.game = self.service.join_game_by_code(joining_user=self.black, room_code=self.game.room_code)
        self.white_token = _make_access_token(self.white)
        self.black_token = _make_access_token(self.black)
        self.outsider_token = _make_access_token(self.outsider)

    def tearDown(self):
        for task in list(_pending_forfeit_tasks.values()):
            task.cancel()
        _pending_forfeit_tasks.clear()

    async def test_auth_isolation_and_realtime_moves(self):
        unauthenticated_socket = WebsocketCommunicator(
            self.application,
            f"/ws/games/{self.game.id}/",
        )
        connected, close_code = await unauthenticated_socket.connect()
        self.assertFalse(connected)
        self.assertEqual(close_code, WS_CLOSE_UNAUTHORIZED)

        outsider_socket = WebsocketCommunicator(
            self.application,
            f"/ws/games/{self.game.id}/?token={self.outsider_token}",
        )
        connected, close_code = await outsider_socket.connect()
        self.assertFalse(connected)
        self.assertEqual(close_code, WS_CLOSE_FORBIDDEN)

        white_socket = WebsocketCommunicator(
            self.application,
            f"/ws/games/{self.game.id}/?token={self.white_token}",
        )
        black_socket = WebsocketCommunicator(
            self.application,
            f"/ws/games/{self.game.id}/?token={self.black_token}",
        )

        self.assertTrue((await white_socket.connect())[0])
        initial_white_event = await white_socket.receive_json_from()
        self.assertEqual(initial_white_event["event"], WS_OUTBOUND_EVENTS["STATE"])
        await white_socket.receive_json_from()

        self.assertTrue((await black_socket.connect())[0])
        initial_black_event = await black_socket.receive_json_from()
        self.assertEqual(initial_black_event["event"], WS_OUTBOUND_EVENTS["STATE"])
        await black_socket.receive_json_from()
        await white_socket.receive_json_from()

        await black_socket.send_json_to(
            {"event": WS_INBOUND_EVENTS["MOVE"], "data": {"uci": "e7e5", "move_number": 0}}
        )
        wrong_turn_error = await black_socket.receive_json_from()
        self.assertEqual(wrong_turn_error["event"], WS_OUTBOUND_EVENTS["ERROR"])

        await white_socket.send_to(text_data="x" * (MAX_WEBSOCKET_MESSAGE_BYTES + 10))
        oversized_error = await white_socket.receive_json_from()
        self.assertEqual(oversized_error["event"], WS_OUTBOUND_EVENTS["ERROR"])

        await white_socket.send_json_to(
            {"event": WS_INBOUND_EVENTS["MOVE"], "data": {"uci": "e2e4", "move_number": 0}}
        )
        white_move_event = await white_socket.receive_json_from()
        black_move_event = await black_socket.receive_json_from()
        self.assertEqual(white_move_event["event"], WS_OUTBOUND_EVENTS["STATE"])
        self.assertEqual(black_move_event["event"], WS_OUTBOUND_EVENTS["STATE"])
        self.assertEqual(white_move_event["data"]["last_move_uci"], "e2e4")
        self.assertEqual(black_move_event["data"]["move_count"], 1)

        await black_socket.send_json_to({"event": WS_INBOUND_EVENTS["RESIGN"], "data": {}})
        white_resign_event = await white_socket.receive_json_from()
        black_resign_event = await black_socket.receive_json_from()
        self.assertEqual(white_resign_event["data"]["status"], Game.Status.COMPLETED)
        self.assertEqual(black_resign_event["data"]["result"], Game.Result.WHITE_WIN)

        await white_socket.disconnect()
        await black_socket.disconnect()

    async def test_suspended_user_websocket_rejected(self):
        await sync_to_async(
            lambda: User.objects.filter(pk=self.white.pk).update(status=User.Status.SUSPENDED)
        )()
        suspended_socket = WebsocketCommunicator(
            self.application,
            f"/ws/games/{self.game.id}/?token={self.white_token}",
        )
        connected, close_code = await suspended_socket.connect()
        self.assertFalse(connected)
        self.assertEqual(close_code, WS_CLOSE_UNAUTHORIZED)
