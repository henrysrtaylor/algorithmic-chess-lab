"""An agent that plays greedy legal moves."""

import chess

from chesslab.agents.base import Player


class GreedyAgent(Player):
    """Picks moves which maximise points/ material on next turn."""

    name = "Greedy"

    def reward(self):
        # TODO
        
        pass
    
    def choose_move(self, board: chess.Board) -> chess.Move:
        # TODO based on reward
        return list(board.legal_moves)[0]
