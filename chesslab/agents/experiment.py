import argparse

from chesslab.agents import Player, RandomAgent
from chesslab.env import ChessEnv
from chesslab.env.game import describe_result, play_game

# The agents you can pick by name. Add new agents here.
AGENTS = {"random": RandomAgent}
HUMAN = "human"


def make_player(choice: str) -> Player | None:
    """Return a new agent, or None for a human (who plays in the window)."""
    return None if choice == HUMAN else AGENTS[choice]()


def main() -> None:
    parser = argparse.ArgumentParser(description="Play a game of chess.")
    choices = [HUMAN, *AGENTS]
    parser.add_argument("--white", choices=choices, default="random")
    parser.add_argument("--black", choices=choices, default="random")
    parser.add_argument(
        "--max-plies", type=int, help="stop the game after this many half-moves"
    )
    args = parser.parse_args()

    white = make_player(args.white)
    black = make_player(args.black)
    env = ChessEnv(max_plies=args.max_plies)

    assert white is not None and black is not None  # humans were ruled out above
    board = play_game(white, black, env)

    white_name = white.name if white else "You"
    black_name = black.name if black else "You"

    print(
        f"{white_name} (white) vs {black_name} (black): "
        f"{describe_result(board)} after {board.ply()} half-moves"
    )


if __name__ == "__main__":
    main()
