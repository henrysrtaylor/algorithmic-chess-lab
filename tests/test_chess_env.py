import chess

from chesslab.env.chess_env import ChessEnv


def test_move_limit_truncates_without_ending_game() -> None:
    env = ChessEnv(max_plies=1)
    env.reset()

    result = env.step(chess.Move.from_uci("e2e4"))

    assert result.truncated is True
    assert result.terminated is False
    assert result.observation.ply() == 1
