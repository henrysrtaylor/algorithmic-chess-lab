"""The chess environment (the backend)."""

# Re-export the main names so users can write `from chesslab.env import ChessEnv`
# instead of reaching into the individual modules.
from chesslab.env.chess_env import ChessEnv, StepResult

__all__ = ["ChessEnv", "StepResult"]
