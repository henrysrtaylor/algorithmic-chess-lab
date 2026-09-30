"""Running matches between players, independent of any user interface."""

from chesslab.match.events import (
    MatchEnded,
    MatchEvent,
    MatchObserver,
    MatchStarted,
    MovePlayed,
)
from chesslab.match.players import MatchAborted, Player
from chesslab.match.result import EndReason, MatchResult
from chesslab.match.runner import MatchRunner

__all__ = [
    "EndReason",
    "MatchAborted",
    "MatchEnded",
    "MatchEvent",
    "MatchObserver",
    "MatchResult",
    "MatchRunner",
    "MatchStarted",
    "MovePlayed",
    "Player",
]
