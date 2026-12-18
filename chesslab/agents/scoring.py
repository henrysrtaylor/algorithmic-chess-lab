"""Common scoring or board evaluation.

Used in Minimax and MCTS (currently)
"""

from typing import TYPE_CHECKING

import chess

if TYPE_CHECKING:
    from chess import Outcome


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


def normalise_score(value: float) -> float:
    """Map nonterminal evaluations into (-1, 1), with 1000 scoring 0.5."""
    return value / (abs(value) + 1000)


def score_ongoing_board(board: chess.Board, colour: chess.Color) -> float:
    """Evaluate an ongoing position for colour without checking its outcome."""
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

    score: float = (
        own_material - opponent_material + positional_reward + castling + pawn_structure
    )

    return score


def score_mcts(
    board: chess.Board,
    colour: chess.Color,
    *,
    outcome: Outcome | None,
) -> float:
    """Use a supplied outcome (None means checked and ongoing), without rechecking."""
    if outcome is not None:
        if outcome.winner is None:
            return 0.0
        return 1.0 if outcome.winner == colour else -1.0
    return normalise_score(score_ongoing_board(board, colour))


def score_minimax(
    board: chess.Board,
    colour: chess.Color,
    *,
    depth: int | None = None,
) -> float:
    """Return raw evaluation, checking terminal results and preferring faster mates."""
    outcome = board.outcome()
    if outcome is not None:
        if outcome.winner is None:
            return 0.0
        mate_reward = _CHECKMATE_REWARD + (depth if depth is not None else 0)
        return mate_reward if outcome.winner == colour else -mate_reward
    return score_ongoing_board(board, colour)
