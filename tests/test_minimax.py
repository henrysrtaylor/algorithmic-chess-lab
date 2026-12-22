import chess
import pytest

from chesslab.agents.minimax_agent import MinimaxAgent
from chesslab.common.agentconfig import MinimaxConfig
from chesslab.env.chess_env import ChessEnv


@pytest.mark.parametrize("pruning", [False, True])
def test_minimax_chooses_mate_in_one(pruning: bool) -> None:
    board = chess.Board("7k/5Q2/6K1/8/8/8/8/8 w - - 0 1")
    agent = MinimaxAgent(MinimaxConfig(depth=1, pruning=pruning))

    move = agent.choose_move(board)

    assert move in board.legal_moves
    # Several moves can mate: check the outcome, not one particular UCI string.
    resulting_board = board.copy()
    resulting_board.push(move)
    assert resulting_board.is_checkmate()


def test_search_preserves_board_and_history() -> None:
    env = ChessEnv(max_plies=1)
    env.reset()
    env.board.push_uci("e2e4")

    original_fen = env.board.fen()
    original_move_stack = env.board.move_stack.copy()
    original_legal_moves = list(env.board.legal_moves)

    agent = MinimaxAgent(MinimaxConfig(depth=2, pruning=True))
    move = agent.choose_move(env.board)

    new_fen = env.board.fen()
    new_move_stack = env.board.move_stack

    assert move in original_legal_moves
    assert original_fen == new_fen
    assert original_move_stack == new_move_stack
