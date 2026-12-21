"""An agent that plays minimax strategy."""

import random

import chess

from chesslab.agents.base import Player
from chesslab.common.agentconfig import MinimaxConfig
from chesslab.common.scoring import score_minimax


class MinimaxAgent(Player):
    """Minimax chess playing agent."""

    name = "Minimax"

    def __init__(self, agent_config: MinimaxConfig | None = None) -> None:
        if agent_config is None:
            agent_config = MinimaxConfig()
        if not isinstance(agent_config, MinimaxConfig):
            raise TypeError("agent_config must be a MinimaxConfig")

        self.depth = agent_config.depth
        self.rng = random.Random(agent_config.seed)
        self.pruning = agent_config.pruning
        self.move_ordering = agent_config.move_ordering

    def _evaluate(
        self, board: chess.Board, colour: chess.Color, depth: int | None
    ) -> float:
        """Evaluate the board from the perspective of the given colour."""
        return score_minimax(board, colour, depth=depth)

    def _move_order_score(self, board: chess.Board, move: chess.Move) -> float:
        
        victim_values = {
            chess.PAWN: 1.0,
            chess.KNIGHT: 3.0,
            chess.BISHOP: 3.5,
            chess.ROOK: 5.0,
            chess.QUEEN: 9.0,
        }
        
        promotion_bonus = 1.5 if move.promotion is not None else 0.0
        
        victim = None
        capture_bonus = 0.0
        if board.is_capture(move):
            victim = (
                chess.PAWN
                if board.is_en_passant(move)
                else board.piece_type_at(move.to_square)
            )
            if victim is not None:
                capture_bonus = victim_values.get(victim, 0.0)
    
        return (
            board.gives_check(move) * 10 +
            capture_bonus +
            promotion_bonus
        ) 
    
    def minimax(
        self,
        board: chess.Board,
        depth: int,
        max_bool: bool,
        colour: chess.Color,
        alpha: float = float("-inf"),
        beta: float = float("inf"),
    ) -> tuple[float, chess.Move | None]:
        """Recursive minimax search using push/pop to avoid board copies.
        Colour the same as utility from perspective of Max player.
        """
        if depth == 0 or board.is_game_over():
            return self._evaluate(board, colour, depth), None

        legal_moves = list(board.legal_moves)
        if not legal_moves:
            return self._evaluate(board, colour, depth), None

        # order using cheap heuristic
        if self.move_ordering:
            legal_moves.sort(
                key=lambda move: self._move_order_score(board, move),
                reverse=True,
            )
        
        best_move = legal_moves[0]

        if max_bool:
            best_reward = -float("inf")
            for move in legal_moves:
                board.push(move)
                reward, _ = self.minimax(board, depth - 1, False, colour, alpha, beta)
                board.pop()

                if reward > best_reward:
                    best_reward = reward
                    best_move = move

                alpha = max(alpha, best_reward) if self.pruning else alpha

                if self.pruning and (alpha >= beta):
                    break

            return best_reward, best_move

        else:
            best_reward = float("inf")
            for move in legal_moves:
                board.push(move)
                reward, _ = self.minimax(board, depth - 1, True, colour, alpha, beta)
                board.pop()

                if reward <= best_reward:
                    best_reward = reward
                    best_move = move

                beta = min(beta, best_reward) if self.pruning else beta

                if self.pruning and (alpha >= beta):
                    break

            return best_reward, best_move

    def choose_move(self, board: chess.Board) -> chess.Move:
        """Select the optimal move according to minimax."""
        _, move = self.minimax(board, self.depth, True, board.turn)
        assert move is not None, "No valid move found."
        return move
