"""Play a game between two agents without a window (headless)."""

import chess

from chesslab.agents import Player
from chesslab.env import ChessEnv


def play_game(white: Player, black: Player, env: ChessEnv) -> chess.Board:
    """Play one game to the end and return the final board.

    Use ``board.result()`` for the score and ``board.outcome()`` for the reason.
    """
    board = env.reset()
    while not board.is_game_over():
        player = white if board.turn == chess.WHITE else black
        # A copy, so an agent searching on its board can't change the real game.
        move = player.choose_move(board.copy())
        if env.step(move).truncated:
            break
    return board


def describe_result(board: chess.Board) -> str:
    """Return the score and reason, e.g. ``"0-1 (checkmate)"``."""
    outcome = board.outcome()
    if outcome is None:
        return "* (unfinished)"
    reason = outcome.termination.name.lower().replace("_", " ")
    return f"{board.result()} ({reason})"
