"""An agent that plays minimax strategy."""

import random
import chess

from chesslab.agents.base import Player

# defined piece values and checkmate reward for the minimax evaluation function
_PIECE_VALUES: dict[chess.PieceType, int] = {
    chess.PAWN: 1,
    chess.KNIGHT: 3,
    chess.BISHOP: 3,
    chess.ROOK: 5,
    chess.QUEEN: 9,
}
_CHECKMATE_REWARD = 10_000

_CENTER_SQUARES = [chess.D4, chess.E4, chess.D5, chess.E5]
_CENTER_POSITIONAL_REWARD = 1

class MinimaxAgent(Player):
    """"""

    name = "Minimax"

    def __init__(self, seed: int | None = None) -> None:
        self.rng = random.Random(seed)
        
    def _evaluate(self, board: chess.Board, colour: chess.Color) -> int:
        """Evaluate the board from the perspective of the given colour.
        
        Evaluates the board based on material, positional control of the center, and checkmate conditions.
        """
        
        # checkmate evaluation
        outcome = board.outcome()
        if outcome is not None:
            if outcome.winner is None:
                return 0
            return _CHECKMATE_REWARD if outcome.winner == colour else -_CHECKMATE_REWARD

        # material evaluation
        own_material = sum(
            value * len(board.pieces(piece_type, colour))
            for piece_type, value in _PIECE_VALUES.items()
        )
        opponent_material = sum(
            value * len(board.pieces(piece_type, not colour))
            for piece_type, value in _PIECE_VALUES.items()
        )
        
        # positional evaluation   
        positional_reward = sum(
            _CENTER_POSITIONAL_REWARD for square in _CENTER_SQUARES if board.piece_at(square) is not None and board.piece_at(square).color == colour
        )  
        
        return own_material - opponent_material + positional_reward
    
    def choose_move(self, board: chess.Board) -> chess.Move:
        """"""            
        return self.rng.choice(list(board.legal_moves))
