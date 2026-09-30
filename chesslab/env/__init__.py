"""Chess environment and reward functions."""

# Re-export the main names so users can write `from chesslab.env import ChessEnv`
# instead of reaching into the individual modules.
from chesslab.env.chess_env import ChessEnv, RewardFn, StepResult
from chesslab.env.rewards import outcome_reward

__all__ = ["ChessEnv", "RewardFn", "StepResult", "outcome_reward"]
