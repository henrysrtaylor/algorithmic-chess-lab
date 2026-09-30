"""Application entry point: choose the players and start a game.

Run with ``uv run python -m chesslab.main --white random --black random``.
"""

import argparse

from chesslab.agents import RandomAgent
from chesslab.env import ChessEnv
from chesslab.game import play_game

# The agents you can pick by name. Add new agents here.
AGENTS = {"random": RandomAgent}


def main() -> None:
    parser = argparse.ArgumentParser(description="Play a game of chess.")
    parser.add_argument("--white", choices=AGENTS, default="random")
    parser.add_argument("--black", choices=AGENTS, default="random")
    parser.add_argument(
        "--max-plies", type=int, help="stop the game after this many half-moves"
    )
    args = parser.parse_args()

    white = AGENTS[args.white]()
    black = AGENTS[args.black]()
    board = play_game(white, black, ChessEnv(max_plies=args.max_plies))

    outcome = board.outcome()
    if outcome:
        reason = outcome.termination.name.lower().replace("_", " ")
    else:
        reason = "move limit reached"
    print(
        f"{white.name} (white) vs {black.name} (black): "
        f"{board.result()} ({reason}) after {board.ply()} half-moves"
    )


if __name__ == "__main__":
    main()
