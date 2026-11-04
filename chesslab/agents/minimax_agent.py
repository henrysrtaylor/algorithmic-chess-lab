"""An agent that plays minimax strategy."""

import random

import chess

from chesslab.agents.base import Player

# Defined piece values and checkmate reward for the minimax evaluation function
_CHECKMATE_REWARD = 10_000  # Far above any material swing so mate always dominates
_PIECE_VALUES: dict[chess.PieceType, int] = {
    chess.PAWN: 100,
    chess.KNIGHT: 300,
    chess.BISHOP: 310,  # Marginally above a knight: bishops are stronger in open play
    chess.ROOK: 500,
    chess.QUEEN: 900,
}

# Piece-square tables drawn as white sees the board: rank 8 at the top, rank 1 last.
_PAWN_ROWS = [
    [0, 0, 0, 0, 0, 0, 0, 0],
    [50, 50, 50, 50, 50, 50, 50, 50],
    [10, 10, 20, 30, 30, 20, 10, 10],
    [5, 5, 10, 25, 25, 10, 5, 5],
    [0, 0, 0, 20, 20, 0, 0, 0],
    [5, -5, -10, 0, 0, -10, -5, 5],
    [5, 10, 10, -20, -20, 10, 10, 5],
    [0, 0, 0, 0, 0, 0, 0, 0],
]
_KNIGHT_ROWS = [
    [-50, -40, -30, -30, -30, -30, -40, -50],
    [-40, -20, 0, 0, 0, 0, -20, -40],
    [-30, 0, 10, 15, 15, 10, 0, -30],
    [-30, 5, 15, 20, 20, 15, 5, -30],
    [-30, 0, 15, 20, 20, 15, 0, -30],
    [-30, 5, 10, 15, 15, 10, 5, -30],
    [-40, -20, 0, 5, 5, 0, -20, -40],
    [-50, -40, -30, -30, -30, -30, -40, -50],
]
_BISHOP_ROWS = [
    [-20, -10, -10, -10, -10, -10, -10, -20],
    [-10, 0, 0, 0, 0, 0, 0, -10],
    [-10, 0, 5, 10, 10, 5, 0, -10],
    [-10, 5, 5, 10, 10, 5, 5, -10],
    [-10, 0, 10, 10, 10, 10, 0, -10],
    [-10, 10, 10, 10, 10, 10, 10, -10],
    [-10, 5, 0, 0, 0, 0, 5, -10],
    [-20, -10, -10, -10, -10, -10, -10, -20],
]
_ROOK_ROWS = [
    [0, 0, 0, 0, 0, 0, 0, 0],
    [5, 10, 10, 10, 10, 10, 10, 5],
    [-5, 0, 0, 0, 0, 0, 0, -5],
    [-5, 0, 0, 0, 0, 0, 0, -5],
    [-5, 0, 0, 0, 0, 0, 0, -5],
    [-5, 0, 0, 0, 0, 0, 0, -5],
    [-5, 0, 0, 0, 0, 0, 0, -5],
    [0, 0, 0, 5, 5, 0, 0, 0],
]
_KING_ROWS = [
    [-30, -40, -40, -50, -50, -40, -40, -30],
    [-30, -40, -40, -50, -50, -40, -40, -30],
    [-30, -40, -40, -50, -50, -40, -40, -30],
    [-30, -40, -40, -50, -50, -40, -40, -30],
    [-20, -30, -30, -40, -40, -30, -30, -20],
    [-10, -20, -20, -20, -20, -20, -20, -10],
    [20, 20, 0, 0, 0, 0, 20, 20],
    [20, 30, 10, 0, 0, 10, 30, 20],
]


def _flatten(rows: list[list[int]]) -> list[int]:
    """Flatten board-view rows into a table indexed by square (A1 = 0)."""
    return [value for row in reversed(rows) for value in row]


# White's tables: one 64-entry list per piece type, indexed by square.
# Queen has no table, so it is scored on material alone.
_WHITE_PSTS: dict[chess.PieceType, list[int]] = {
    chess.PAWN: _flatten(_PAWN_ROWS),
    chess.KNIGHT: _flatten(_KNIGHT_ROWS),
    chess.BISHOP: _flatten(_BISHOP_ROWS),
    chess.ROOK: _flatten(_ROOK_ROWS),
    chess.KING: _flatten(_KING_ROWS),
}
# Black tables are flipped once here so evaluation indexes both colours by square.
_PSTS: dict[chess.Color, dict[chess.PieceType, list[int]]] = {
    chess.WHITE: _WHITE_PSTS,
    chess.BLACK: {
        piece_type: [table[chess.square_mirror(sq)] for sq in chess.SQUARES]
        for piece_type, table in _WHITE_PSTS.items()
    },
}

# Castling: small reward once castled (the king table also rewards those squares),
# larger penalty for losing the right without castling.
_CASTLED_REWARD = 10
_LOST_CASTLING_PENALTY = 30
_CASTLED_KING_SQUARES = {
    chess.WHITE: (chess.G1, chess.C1),
    chess.BLACK: (chess.G8, chess.C8),
}

# Mobility: per legal move, kept small so it only separates similar positions.
_MOBILITY_WEIGHT = 3

# Pawn structure penalties, applied per pawn.
_DOUBLED_PAWN_PENALTY = 15
_ISOLATED_PAWN_PENALTY = 10


def _castling_score(board: chess.Board, colour: chess.Color) -> int:
    """Reward a castled king, penalise losing castling rights without castling."""
    if board.has_castling_rights(colour):
        return 0  # Castling is still available, so neither rewarded nor penalised
    if board.king(colour) in _CASTLED_KING_SQUARES[colour]:
        return _CASTLED_REWARD
    return -_LOST_CASTLING_PENALTY


def _positional_score(board: chess.Board, colour: chess.Color) -> int:
    """Sum piece-square table values for all of a colour's pieces."""
    return sum(
        table[sq]
        for piece_type, table in _PSTS[colour].items()
        for sq in board.pieces(piece_type, colour)
    )


def _mobility_score(board: chess.Board, colour: chess.Color) -> int:
    """Side-to-move legal move count, signed for colour, times the weight."""
    count = board.legal_moves.count()
    # Only the side to move is counted, so the sign flips on the opponent's turn.
    return _MOBILITY_WEIGHT * (count if board.turn == colour else -count)


def _pawn_structure_score(board: chess.Board, colour: chess.Color) -> int:
    """Penalise doubled and isolated pawns."""
    own_pawns = board.pieces(chess.PAWN, colour)

    # One per pawn, e.g. [0, 0, 6, 7]
    own_files = [chess.square_file(sq) for sq in own_pawns]
    score = 0

    for file in set(own_files):
        score -= _DOUBLED_PAWN_PENALTY * (own_files.count(file) - 1)  # Zero if only one
        if file - 1 not in own_files and file + 1 not in own_files:  # No neighbours
            score -= _ISOLATED_PAWN_PENALTY * own_files.count(file)

    return score


class MinimaxAgent(Player):
    """Minimax chess playing agent."""

    name = "Minimax"

    def __init__(
        self, depth: int = 4, pruning: bool = True, seed: int | None = None
    ) -> None:
        assert isinstance(depth, int) and depth > 0, "Depth must be a positive integer."
        self.depth = depth
        self.rng = random.Random(seed)
        self.pruning = pruning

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

        # Every term is (colour - opponent), so the score is zero-sum.
        positional_reward = _positional_score(board, colour) - _positional_score(
            board, not colour
        )

        castling = _castling_score(board, colour) - _castling_score(board, not colour)
        pawn_structure = _pawn_structure_score(board, colour) - _pawn_structure_score(
            board, not colour
        )
        mobility = _mobility_score(board, colour)  # Already signed for colour

        return (
            own_material
            - opponent_material
            + positional_reward
            + castling
            + pawn_structure
            + mobility
        )

    def minimax(
        self,
        board: chess.Board,
        depth: int,
        max_bool: bool,
        colour: chess.Color,
        alpha: float = float("-inf"),
        beta: float = float("inf"),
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
                reward, _ = self.minimax(board, depth - 1, False, colour, alpha, beta)
                board.pop()

                if reward > best_reward:
                    best_reward = reward
                    best_move = move

                alpha = max(alpha, best_reward) if self.pruning else alpha

                if self.pruning and (alpha >= beta):
                    break

            return int(best_reward), best_move

        else:
            best_reward = float("inf")
            for move in legal_moves:
                board.push(move)
                reward, _ = self.minimax(board, depth - 1, True, colour, alpha, beta)
                board.pop()

                if reward <= best_reward:
                    best_reward = reward
                    best_move = move

                beta = min(beta, best_reward) if self.pruning else beta

                if self.pruning and (alpha >= beta):
                    break

            return int(best_reward), best_move

    def choose_move(self, board: chess.Board) -> chess.Move:
        """Select the optimal move according to minimax."""
        _, move = self.minimax(board, self.depth, True, board.turn)
        assert move is not None, "No valid move found."
        return move
