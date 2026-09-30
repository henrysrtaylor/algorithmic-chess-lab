"""The base class every participant in a match inherits from.

Humans, built-in agents and external engines all subclass :class:`Player`, so
the match runner never needs to know who (or what) is choosing the moves.
"""

from abc import ABC, abstractmethod

import chess


class Player(ABC):
    """Base class for anything that can choose a move for the side to move.

    Subclasses must implement :meth:`choose_move`. Subclasses that define their
    own ``__init__`` should call ``super().__init__(name)``.

    Example:
        >>> class FirstLegalMove(Player):
        ...     def choose_move(self, board):
        ...         return next(iter(board.legal_moves))
    """

    def __init__(self, name: str | None = None) -> None:
        """Create the player.

        Args:
            name: A human-readable name used in events, results and logs.
                Defaults to the class name.
        """
        self.name = name or type(self).__name__

    @abstractmethod
    def choose_move(self, board: chess.Board) -> chess.Move:
        """Return a legal move for ``board.turn``.

        Args:
            board: A private copy of the current position. The player may
                mutate it freely (e.g. push/pop during search) without
                affecting the real game.
        """

    def __repr__(self) -> str:
        return f"{type(self).__name__}(name={self.name!r})"


class MatchAborted(Exception):
    """Raised by a player to stop the match without a result.

    For example, when a human closes the window or types ``quit``.
    """
