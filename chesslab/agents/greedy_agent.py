"""An agent that plays greedy legal moves."""

import random

import chess

from chesslab.agents.base import Player
from chesslab.common.agentconfig import GreedyConfig

# defined piece values and checkmate reward for the greedy evaluation function
_PIECE_VALUES: dict[chess.PieceType, int] = {
    chess.PAWN: 1,
    chess.KNIGHT: 3,
    chess.BISHOP: 3,
    chess.ROOK: 5,
    chess.QUEEN: 9,
}
_CHECKMATE_REWARD = 10_000


class GreedyAgent(Player):
    """Pick moves that maximize terminal outcomes and immediate material."""

    name = "Greedy"

    def __init__(self, agent_config: GreedyConfig | None = None) -> None:
        if agent_config is None:
            agent_config = GreedyConfig()
        if not isinstance(agent_config, GreedyConfig):
            raise TypeError("agent_config must be a GreedyConfig")

        self.rng = random.Random(agent_config.seed)

    def _evaluate(self, board: chess.Board, colour: chess.Color) -> int:
        """Score ``board`` from ``colour``'s perspective.
        Finds the value of the board which maximises high value material of the
        given colour, minus the value of the opponent's material.
        """
        outcome = board.outcome()
        if outcome is not None:
            if outcome.winner is None:
                return 0
            return _CHECKMATE_REWARD if outcome.winner == colour else -_CHECKMATE_REWARD

        own_material = sum(
            value * len(board.pieces(piece_type, colour))
            for piece_type, value in _PIECE_VALUES.items()
        )
        opponent_material = sum(
            value * len(board.pieces(piece_type, not colour))
            for piece_type, value in _PIECE_VALUES.items()
        )
        return own_material - opponent_material

    def choose_move(self, board: chess.Board) -> chess.Move:
        """Choose the move that maximizes the immediate material and terminal outcomes.
        iterates over all legal moves and selects the one with the highest reward.
        """
        colour = board.turn  # get colour
        best_evaluate: int | None = None
        best_moves: list[chess.Move] = []

        for move in list(board.legal_moves):
            # print(move, self._evaluate(board, colour))
            board.push(move)
            try:
                reward = self._evaluate(board, colour)
            finally:
                board.pop()

            if best_evaluate is None or reward > best_evaluate:
                best_evaluate = reward
                best_moves = [move]
            elif reward == best_evaluate:
                best_moves.append(move)

        return self.rng.choice(best_moves)
