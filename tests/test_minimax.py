import chess
import pytest

from chesslab.agents.minimax_agent import MinimaxAgent
from chesslab.common.agentconfig import MinimaxConfig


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
