"""An agent that plays random legal moves."""

import random

import chess

from chesslab.agents.base import Player


class RandomAgent(Player):
    """Picks a random legal move. Pass a seed to make its games repeatable."""

    name = "Random"

    def __init__(self, seed: int | None = None) -> None:
        self.rng = random.Random(seed)

    def choose_move(self, board: chess.Board) -> chess.Move:
        return self.rng.choice(list(board.legal_moves))
