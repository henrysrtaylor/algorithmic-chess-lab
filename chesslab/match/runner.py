"""The UI-independent game loop shared by every way of playing.

Human vs agent, agent vs agent, tournaments and evaluations all run a match
through :class:`MatchRunner`. Display is not its concern: anything that wants
to follow the game (terminal, graphical board, recorder) attaches as an
observer, and with no observers the match runs headless.
"""

import logging
import threading
from collections.abc import Iterable

import chess

from chesslab.env import ChessEnv
from chesslab.match.events import (
    MatchEnded,
    MatchEvent,
    MatchObserver,
    MatchStarted,
    MovePlayed,
)
from chesslab.match.players import MatchAborted, Player
from chesslab.match.result import EndReason, MatchResult

logger = logging.getLogger(__name__)


class MatchRunner:
    """Plays one game between two players on a :class:`ChessEnv`.

    The runner owns the turn loop: it asks the side to move for a move,
    validates and applies it, publishes events, and decides when and why the
    match ends.

    Players that return an illegal move or raise an exception forfeit the game.
    A player may raise :class:`MatchAborted` to stop without a result, and
    another thread may call :meth:`request_stop` to do the same.
    """

    def __init__(
        self,
        white: Player,
        black: Player,
        *,
        env: ChessEnv | None = None,
        observers: Iterable[MatchObserver] = (),
    ) -> None:
        """Create a runner.

        Args:
            white: The player for the white pieces.
            black: The player for the black pieces.
            env: The environment to play in. Its ``max_plies`` and reward
                function apply. Defaults to a fresh :class:`ChessEnv`.
            observers: Receivers for match events. None means headless (no frontend).
        """
        self.players: dict[chess.Color, Player] = {
            chess.WHITE: white,
            chess.BLACK: black,
        }
        self.env = env if env is not None else ChessEnv()
        self.observers: list[MatchObserver] = list(observers)
        self._stop_requested = threading.Event()

    def request_stop(self) -> None:
        """Ask the match to stop as soon as the current move is chosen.

        Safe to call from any thread. A move chosen after the request is
        discarded and the match ends as ``ABORTED``.
        """
        self._stop_requested.set()

    def play(self, fen: str | None = None) -> MatchResult:
        """Play a complete match and return its result.

        Args:
            fen: Optional starting position. Defaults to the standard start.
        """
        self._stop_requested.clear()
        self.env.reset(fen)
        starting_fen = self.env.board.fen()
        white, black = self.players[chess.WHITE], self.players[chess.BLACK]
        self._publish(MatchStarted(white.name, black.name, self.env.board.copy()))

        truncated = False
        while True:
            board = self.env.board
            if board.is_game_over():
                outcome = board.outcome()
                return self._finish(
                    starting_fen,
                    EndReason.RULES,
                    winner=outcome.winner if outcome else None,
                    outcome=outcome,
                )
            if truncated:
                return self._finish(starting_fen, EndReason.MAX_PLIES)
            if self._stop_requested.is_set():
                return self._finish(starting_fen, EndReason.ABORTED)

            mover = board.turn
            player = self.players[mover]
            try:
                move = player.choose_move(board.copy())
            except MatchAborted as error:
                return self._finish(
                    starting_fen, EndReason.ABORTED, detail=str(error) or None
                )
            except Exception as error:
                logger.exception("Player %r raised while choosing a move", player.name)
                return self._finish(
                    starting_fen,
                    EndReason.PLAYER_ERROR,
                    winner=not mover,
                    detail=f"{player.name}: {type(error).__name__}: {error}",
                )

            if self._stop_requested.is_set():
                return self._finish(starting_fen, EndReason.ABORTED)

            if not isinstance(move, chess.Move) or move not in board.legal_moves:
                return self._finish(
                    starting_fen,
                    EndReason.ILLEGAL_MOVE,
                    winner=not mover,
                    detail=f"{player.name} played illegal move {move!r}",
                )

            san = board.san(move)
            step = self.env.step(move)
            truncated = step.truncated
            self._publish(
                MovePlayed(
                    move=move,
                    san=san,
                    color=mover,
                    ply=step.info["ply"],
                    reward=step.reward,
                    board=step.observation.copy(),
                )
            )

    def _finish(
        self,
        starting_fen: str,
        reason: EndReason,
        *,
        winner: chess.Color | None = None,
        outcome: chess.Outcome | None = None,
        detail: str | None = None,
    ) -> MatchResult:
        board = self.env.board
        result = MatchResult(
            white=self.players[chess.WHITE].name,
            black=self.players[chess.BLACK].name,
            reason=reason,
            winner=winner,
            outcome=outcome,
            moves=tuple(board.move_stack),
            starting_fen=starting_fen,
            final_fen=board.fen(),
            detail=detail,
        )
        self._publish(MatchEnded(result))
        return result

    def _publish(self, event: MatchEvent) -> None:
        for observer in self.observers:
            observer.on_event(event)
