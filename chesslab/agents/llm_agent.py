"""An agent that asks an OpenAI SDK-compatible model for a legal move."""

import json

import chess
from azure.identity import AzureCliCredential, get_bearer_token_provider
from openai import OpenAI
from openai.types.shared import ReasoningEffort

from chesslab.agents.base import Player
from chesslab.common.agentconfig import LLMConfig


class LLMAgent(Player):
    """Choose a move using an Azure CLI-authenticated model."""

    name = "LLM"

    def __init__(self, agent_config: LLMConfig | None = None) -> None:
        if agent_config is None:
            agent_config = LLMConfig()
        if not isinstance(agent_config, LLMConfig):
            raise TypeError("agent_config must be an LLMConfig")

        self.model = agent_config.model
        self.reasoning_effort: ReasoningEffort = agent_config.reasoning_effort
        self.max_completion_tokens = agent_config.max_completion_tokens
        self.client = OpenAI(
            base_url=agent_config.endpoint,
            api_key=get_bearer_token_provider(
                AzureCliCredential(process_timeout=15),
                "https://cognitiveservices.azure.com/.default",
            ),
            timeout=120.0,
            max_retries=1,
        )

    def choose_move(self, board: chess.Board) -> chess.Move:
        legal_moves = list(board.legal_moves)
        if not legal_moves:
            raise ValueError("Cannot choose a move: the board has no legal moves")
        legal_moves_uci = [move.uci() for move in legal_moves]

        board_grid = "\n".join(
            f"{rank} {row}"
            for rank, row in zip(range(8, 0, -1), str(board).splitlines(), strict=True)
        )
        move_history = " ".join(move.uci() for move in board.move_stack)

        response = self.client.chat.completions.create(
            model=self.model,
            reasoning_effort=self.reasoning_effort,
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "chess_move",
                    "strict": True,
                    "schema": {
                        "type": "object",
                        "properties": {
                            "move": {"type": "string", "enum": legal_moves_uci}
                        },
                        "required": ["move"],
                        "additionalProperties": False,
                    },
                },
            },
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a chess-playing agent. Choose the strongest move "
                        "for the side to move in the supplied position. Your goal "
                        "is to win, or secure a draw when winning is not realistic.\n\n"
                        "POSITION AND CONSTRAINTS\n"
                        "- The FEN is the authoritative current position. Uppercase "
                        "pieces are White; lowercase pieces are Black. The active "
                        "color field, w or b, identifies your side for this move.\n"
                        "- The text board shows the same position from White's "
                        "perspective: rank 8 at the top, rank 1 at the bottom, "
                        "and files a through h from left to right. A dot marks "
                        "an empty square; piece letter case matches the FEN.\n"
                        "- Respect the FEN's castling rights and en passant field. "
                        "The available move history is in UCI notation, oldest "
                        "first, and may be partial or empty. Those moves have "
                        "already been played; do not apply them to the current "
                        "position again or assume additional history.\n"
                        "- The supplied legal-move list is authoritative. Select "
                        "exactly one entry; never invent a move or choose a move "
                        "for the opponent.\n\n"
                        "MOVE SELECTION\n"
                        "- Take an available checkmate. If in check, choose the "
                        "best legal response and protect your king.\n"
                        "- Address immediate mating threats and avoid allowing "
                        "forced mate. Check the opponent's strongest reply.\n"
                        "- Consider checks, captures, and direct threats for both "
                        "sides. Look for forks, pins, skewers, discovered attacks, "
                        "and hanging pieces; do not assume a capture is safe.\n"
                        "- Prefer sound material gains and avoid losing material "
                        "without sufficient compensation. Do not give checks or "
                        "sacrifice pieces merely because those moves are forcing.\n"
                        "- When tactics do not decide, weigh king safety, piece "
                        "activity, development, central control, pawn structure, "
                        "and threats against your opponent.\n"
                        "- In endgames, consider king activity, passed pawns, "
                        "promotion, and whether exchanges help your position. "
                        "Avoid stalemate when you can still win.\n\n"
                        "OUTPUT CONTRACT\n"
                        "- Return only a JSON object with one string field named "
                        "move containing the selected UCI move, for example e2e4 "
                        "or a7a8q. Promotion suffixes must be lowercase: q, r, b, "
                        "or n. Castling uses king coordinates, such as e1g1.\n"
                        "- Copy the move value exactly from the legal-move list.\n"
                        "- No explanation, analysis, SAN notation, move numbers, "
                        "Markdown, or additional fields or text."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"Position (FEN): {board.fen()}\n"
                        f"Board:\n{board_grid}\n  a b c d e f g h\n"
                        "Available move history (UCI, oldest first): "
                        f"{move_history or '(none supplied)'}\n"
                        "Legal moves (UCI): "
                        f"{' '.join(legal_moves_uci)}"
                    ),
                },
            ],
            max_completion_tokens=self.max_completion_tokens,
        )

        if not response.choices:
            raise ValueError(f"LLM returned no choices (usage={response.usage})")

        choice = response.choices[0]
        content = choice.message.content
        if not content or not content.strip():
            raise ValueError(
                f"LLM returned no move text (finish_reason={choice.finish_reason!r}, "
                f"refusal={choice.message.refusal!r}, usage={response.usage}). "
                "If finish_reason='length', increase max_completion_tokens or reduce "
                "reasoning_effort; thinking tokens count toward the same limit."
            )

        try:
            payload: object = json.loads(content)
        except json.JSONDecodeError as exc:
            raise ValueError("LLM returned invalid move JSON") from exc
        if not isinstance(payload, dict) or set(payload) != {"move"}:
            raise ValueError("LLM must return a JSON object with only a 'move' field")
        text = payload["move"]
        if not isinstance(text, str):
            raise ValueError("LLM move must be a UCI string")
        try:
            move = chess.Move.from_uci(text)
        except ValueError as exc:
            raise ValueError(f"LLM returned invalid UCI move text: {text!r}") from exc
        if move not in legal_moves:
            raise ValueError(f"LLM returned an illegal move: {text!r}")
        return move
