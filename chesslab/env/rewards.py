"""Reward functions for the chess environment.

A reward function maps the current board - already advanced by the move being
scored - to a scalar reward from the perspective of the player who just moved.
"""

import chess


def outcome_reward(board: chess.Board) -> float:
    """Return a reward based only on the game outcome.

    ``+1.0`` when the side that just moved delivered checkmate, ``0.0`` for a
    draw or a game that is still in progress. Because ``board.turn`` has already
    flipped to the opponent after the move, a checkmate in this position means
    the side to move is mated -- i.e. the player who just moved won.
    """
    # There is no -1.0 case: a player can't be checkmated by their own move, so
    # from the mover's point of view the only decisive outcome is a win.
    if board.is_checkmate():
        return 1.0
    return 0.0
