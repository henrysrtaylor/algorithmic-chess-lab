"""An agent that plays random legal moves."""

import random

import chess

from chesslab.agents.base import Player
from chesslab.common.agentconfig import RandomConfig


class RandomAgent(Player):
    """Picks random legal moves; configure a seed for repeatable move choices."""

    name = "Random"

    def __init__(self, agent_config: RandomConfig | None = None) -> None:
        if agent_config is None:
            agent_config = RandomConfig()
        if not isinstance(agent_config, RandomConfig):
            raise TypeError("agent_config must be a RandomConfig")

        self.rng = random.Random(agent_config.seed)

    def choose_move(self, board: chess.Board) -> chess.Move:
        return self.rng.choice(list(board.legal_moves))
