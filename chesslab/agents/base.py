"""The base class every agent inherits from."""

from abc import ABC, abstractmethod

import chess


class Player(ABC):
    """Something that chooses moves. Subclasses must implement choose_move."""

    name = "Player"

    @abstractmethod
    def choose_move(self, board: chess.Board) -> chess.Move:
        """Return a legal move for the side to move on ``board``.

        ``board`` is a copy, so the agent may push/pop moves on it freely.
        """
