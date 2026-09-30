"""The structured outcome of a finished match."""

from dataclasses import dataclass
from enum import StrEnum

import chess


class EndReason(StrEnum):
    """Why a match stopped."""

    RULES = "rules"
    """The game ended by the rules of chess (checkmate or a draw); see
    :attr:`MatchResult.outcome` for the details."""

    MAX_PLIES = "max_plies"
    """The environment's ``max_plies`` cap was reached (unfinished game)."""

    ILLEGAL_MOVE = "illegal_move"
    """A player returned an illegal move and forfeited."""

    PLAYER_ERROR = "player_error"
    """A player raised an exception and forfeited."""

    ABORTED = "aborted"
    """The match was stopped externally or by a player (no result)."""


@dataclass(frozen=True, slots=True)
class MatchResult:
    """Everything needed to score, log or replay a finished match.

    Attributes:
        white: Name of the white player.
        black: Name of the black player.
        reason: Why the match stopped.
        winner: The winning colour, or ``None`` for a draw/unfinished game.
        outcome: The python-chess outcome when ``reason`` is ``RULES``.
        moves: Every move played, in order, from ``starting_fen``.
        starting_fen: The position the match started from.
        final_fen: The position the match ended in.
        detail: Optional explanation, e.g. the illegal move or error message.
    """

    white: str
    black: str
    reason: EndReason
    winner: chess.Color | None
    outcome: chess.Outcome | None
    moves: tuple[chess.Move, ...]
    starting_fen: str
    final_fen: str
    detail: str | None = None

    @property
    def result(self) -> str:
        """The PGN-style score: ``1-0``, ``0-1``, ``1/2-1/2`` or ``*``."""
        if self.winner == chess.WHITE:
            return "1-0"
        if self.winner == chess.BLACK:
            return "0-1"
        if self.reason is EndReason.RULES:
            return "1/2-1/2"
        return "*"

    @property
    def plies(self) -> int:
        """The number of half-moves played."""
        return len(self.moves)
