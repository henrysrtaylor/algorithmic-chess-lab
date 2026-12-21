import pytest

from chesslab.common.agentconfig import MinimaxConfig, MctsConfig


@pytest.mark.parametrize("depth", [0, -1])
def test_minimax_rejects_non_positive_depth(depth: int) -> None:
    with pytest.raises(ValueError, match="depth must be positive"):
        MinimaxConfig(depth=depth)


@pytest.mark.parametrize("depth", [True, False])
def test_minimax_rejects_boolean_depth(depth: bool) -> None:
    with pytest.raises(TypeError, match="depth must be an int"):
        MinimaxConfig(depth=depth)


@pytest.mark.parametrize("time_s", [-1])
def test_mcts_rejects_non_positive_time(time_s: int) -> None:
    with pytest.raises(ValueError, match="time_s must be positive"):
        MctsConfig(time_s=time_s)


@pytest.mark.parametrize("max_rollout", [True, False])
def test_mcts_rejects_boolean_rollout_time(max_rollout: bool) -> None:
    with pytest.raises(TypeError, match="max_rollout must be an int"):
        MctsConfig(max_rollout=max_rollout)
    
    
@pytest.mark.parametrize(
    "max_rollout, time_s, exploration_parameter",
    [
        [10, 2, 2],
        [5, 3, 0.5]
    ],
)
def test_mcts_accepts_correct_config(
    max_rollout: int,
    time_s: int, 
    exploration_parameter: float,
) -> None:
    config = MctsConfig(
            max_rollout=max_rollout,
            time_s=time_s,
            exploration_parameter=exploration_parameter
        )
    
    assert config.max_rollout == max_rollout
    assert config.time_s == time_s
    assert config.exploration_parameter == exploration_parameter
     
            