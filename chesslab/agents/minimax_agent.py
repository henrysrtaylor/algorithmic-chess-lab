"""An agent that plays minimax strategy."""

import random

import chess

from chesslab.agents.base import Player

# Defined piece values and checkmate reward for the minimax evaluation function
_PIECE_VALUES: dict[chess.PieceType, int] = {
    chess.PAWN: 100,
    chess.KNIGHT: 300,
    chess.BISHOP: 310,
    chess.ROOK: 500,
    chess.QUEEN: 900,
}
_CHECKMATE_REWARD = 10_000

_CENTER_SQUARES = [chess.D4, chess.E4, chess.D5, chess.E5]
_CENTER_POSITIONAL_REWARD = 1

# add castleing reward and penaty
# add each piece reward such as rank award for pawns, knights in center
# add promo reward
# add num moves small multiplier
# penaty for double pawns, small multplier for pawns with none ahead

# add alpha-beta pruning
# add config option

class MinimaxAgent(Player):
    """Minimax chess playing agent."""

    name = "Minimax"

    def __init__(self, depth: int = 3, seed: int | None = None) -> None:
        assert isinstance(depth, int) and depth > 0, "Depth must be a positive integer."
        self.depth = depth
        self.rng = random.Random(seed)

    def _evaluate(self, board: chess.Board, colour: chess.Color, depth: int) -> int:
        """Evaluate the board from the perspective of the given colour."""
        outcome = board.outcome()
        if outcome is not None:
            if outcome.winner is None:
                return 0  # Draw
            # Include depth to favor faster checkmates and delay losing
            mate_score = _CHECKMATE_REWARD + depth
            return mate_score if outcome.winner == colour else -mate_score

        # Material evaluation
        own_material = sum(
            value * len(board.pieces(piece_type, colour))
            for piece_type, value in _PIECE_VALUES.items()
        )
        opponent_material = sum(
            value * len(board.pieces(piece_type, not colour))
            for piece_type, value in _PIECE_VALUES.items()
        )

        # Positional evaluation (center control)
        positional_reward = sum(
            _CENTER_POSITIONAL_REWARD
            for square in _CENTER_SQUARES
            if (piece := board.piece_at(square)) is not None and piece.color == colour
        )

        return own_material - opponent_material + positional_reward

    def minimax(
        self, board: chess.Board, depth: int, max_bool: bool, colour: chess.Color
    ) -> tuple[int, chess.Move | None]:
        """Recursive minimax search using push/pop to avoid board copies.
        Colour the same as utility from perspective of Max player.
        """
        if depth == 0 or board.is_game_over():
            return self._evaluate(board, colour, depth), None

        legal_moves = list(board.legal_moves)
        if not legal_moves:
            return self._evaluate(board, colour, depth), None

        best_move = legal_moves[0]

        if max_bool:
            best_reward = -float("inf")
            for move in legal_moves:
                board.push(move)
                reward, _ = self.minimax(board, depth - 1, False, colour)
                board.pop()

                if reward > best_reward:
                    best_reward = reward
                    best_move = move
            return int(best_reward), best_move

        else:
            best_reward = float("inf")
            for move in legal_moves:
                board.push(move)
                reward, _ = self.minimax(board, depth - 1, True, colour)
                board.pop()

                if reward <= best_reward:
                    best_reward = reward
                    best_move = move
            return int(best_reward), best_move

    def choose_move(self, board: chess.Board) -> chess.Move:
        """Select the optimal move according to minimax."""
        _, move = self.minimax(board, self.depth, True, board.turn)
        assert move is not None, "No valid move found."
        return move
