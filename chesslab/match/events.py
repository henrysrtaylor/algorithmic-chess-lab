"""Events published by the match runner, and the observer interface.

Observers are how anything *outside* the game loop follows a match: a terminal
printer, the graphical board, a PGN recorder, or nothing at all when running
headless. Every board carried by an event is a private copy.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass

import chess

from chesslab.match.result import MatchResult


@dataclass(frozen=True, slots=True)
class MatchStarted:
    """Published once, before the first move is requested."""

    white: str
    black: str
    board: chess.Board


@dataclass(frozen=True, slots=True)
class MovePlayed:
    """Published after each move has been applied to the game.

    Attributes:
        move: The move that was played.
        san: The move in SAN, computed in the position before it was played.
        color: The side that played the move.
        ply: The board's ply count after the move.
        reward: The environment reward for the side that moved.
        board: The position after the move.
    """

    move: chess.Move
    san: str
    color: chess.Color
    ply: int
    reward: float
    board: chess.Board


@dataclass(frozen=True, slots=True)
class MatchEnded:
    """Published once, when the match stops for any reason."""

    result: MatchResult


type MatchEvent = MatchStarted | MovePlayed | MatchEnded


class MatchObserver(ABC):
    """Base class for anything that follows a match as it is played."""

    @abstractmethod
    def on_event(self, event: MatchEvent) -> None:
        """Handle one event. Called on the thread running the match."""
