import pytest
from chess import Board

from chesslab.agents.mcts_agent import MCTS, MctsAgent
from chesslab.common.agentconfig import MctsConfig
from chesslab.env.chess_env import ChessEnv


def test_mcts_takes_mate_in_one_without_searching() -> None:
    board = Board("7k/5Q2/6K1/8/8/8/8/8 w - - 0 1")
    original_fen = board.fen()
    search = MCTS(board, time_s=1, max_rollout=0, exploration_parameter=2)
    move = search.choose_move()

    assert search.tree[0].num_vists == 0
    assert board.fen() == original_fen
    board.push(move)
    assert board.is_checkmate()


def test_agent_can_disable_decisive_moves(monkeypatch: pytest.MonkeyPatch) -> None:
    def unexpected_probe(_board: Board) -> None:
        pytest.fail("The mate-in-one check should be skipped")

    monkeypatch.setattr(MCTS, "_find_mate_in_one", staticmethod(unexpected_probe))
    board = Board("7k/5Q2/6K1/8/8/8/8/8 w - - 0 1")
    agent = MctsAgent(MctsConfig(time_s=1, max_rollout=0, decisive_moves=False))

    assert agent.choose_move(board) in board.legal_moves


def test_mcts_returns_legal_move_without_changing_board() -> None:
    env = ChessEnv(max_plies=1)
    env.reset()
    env.board.push_uci("e2e4")

    original_fen = env.board.fen()
    original_move_stack = env.board.move_stack.copy()
    original_legal_moves = list(env.board.legal_moves)

    agent = MctsAgent(MctsConfig(time_s=1, max_rollout=2, seed=37))
    move = agent.choose_move(env.board)

    new_fen = env.board.fen()
    new_move_stack = env.board.move_stack

    assert move in original_legal_moves
    assert original_fen == new_fen
    assert original_move_stack == new_move_stack


def test_backpropagation_accumulates_scores_and_visits() -> None:
    score_1 = 0.9
    score_2 = 0.2

    env = ChessEnv(max_plies=1)
    env.reset()
    env.board.push_uci("e2e4")

    search = MCTS(
        init_state=env.board,
        time_s=1,
        max_rollout=2,
        exploration_parameter=2,
    )
    root = search.tree[0]
    child = search.expansion(root)
    sibling_id = next(node_id for node_id in root.s_children if node_id != child.s_name)
    sibling = search.tree[sibling_id]

    search.backpropagation(child, score_1)
    search.backpropagation(child, score_2)

    assert child.num_vists == 2
    # approx tolerates tiny rounding differences when
    # accumulating floating-point scores.
    assert child.total_score == pytest.approx(score_1 + score_2)
    assert root.num_vists == 2
    assert root.total_score == pytest.approx(score_1 + score_2)

    # Backpropagation must not update a different branch.
    assert sibling.num_vists == 0
    assert sibling.total_score == 0.0
