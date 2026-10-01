"""The chess environment: the backend that agents and the front end talk to.

python-chess's Board does all the chess rules (legal moves, castling, en
passant, promotion, draws). ChessEnv adds what an agent environment needs on
top: starting a game, applying a move, and knowing when to stop.

The environment only reports the objective outcome of a game (via the board:
``board.outcome()`` / ``board.result()``). Judging how good a position is,
such as an evaluation or reward function, is each agent's own business.
"""

from typing import NamedTuple

import chess


class StepResult(NamedTuple):
    """What :meth:`ChessEnv.step` returns.

    A NamedTuple is a tuple with named items: use ``result.terminated``, or
    unpack it as ``board, terminated, truncated = env.step(move)``.
    """

    observation: chess.Board  # the board after the move
    terminated: bool  # the game ended by the rules (checkmate or a draw)
    truncated: bool  # the game hit max_plies before ending


class ChessEnv:
    """A chess game that agents can play by calling :meth:`step`."""

    def __init__(self, max_plies: int | None = None) -> None:
        """Create the environment.

        Args:
            max_plies: Stop the game after this many half-moves. None = no limit.
        """
        self.max_plies = max_plies
        self.board = chess.Board()

    def reset(self, fen: str | None = None) -> chess.Board:
        """Start a new game, from the standard position or from ``fen``."""
        self.board = chess.Board(fen) if fen else chess.Board()
        return self.board

    def legal_actions(self) -> list[chess.Move]:
        """Return the legal moves in the current position."""
        return list(self.board.legal_moves)

    def step(self, move: chess.Move) -> StepResult:
        """Play ``move`` for the side to move and report what happened.

        Raises:
            ValueError: If the move is not legal in the current position.
        """
        if move not in self.board.legal_moves:
            raise ValueError(f"Illegal move {move.uci()} in {self.board.fen()}")

        self.board.push(move)  # also switches board.turn to the other side

        # Draws a player must *claim* (threefold repetition, 50-move rule) don't
        # count here; checkmate, stalemate, insufficient material, the 75-move
        # rule and fivefold repetition do.
        terminated = self.board.is_game_over()
        # ply() counts half-moves since the start of the game (for a FEN start,
        # it is worked out from the FEN's move number).
        truncated = self.max_plies is not None and self.board.ply() >= self.max_plies
        return StepResult(self.board, terminated, truncated)
