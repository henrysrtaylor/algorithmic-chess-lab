import chess
import pytest

from chesslab.env.chess_env import ChessEnv


def test_move_limit_truncates_without_ending_game() -> None:
    env = ChessEnv(max_plies=1)
    env.reset()

    result = env.step(chess.Move.from_uci("e2e4"))

    assert result.truncated is True
    assert result.terminated is False
    assert result.observation.ply() == 1


def test_illegal_move_leaves_board_unchanged() -> None:
    env = ChessEnv(max_plies=1)
    env.reset()
    original_fen = env.board.fen()

    with pytest.raises(ValueError, match="Illegal move"):
        env.step(chess.Move.from_uci("e2e5"))

    new_fen = env.board.fen()

    assert original_fen == new_fen
