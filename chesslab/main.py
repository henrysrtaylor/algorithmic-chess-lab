"""Application entry point: configure the players and start a game."""

from chesslab.agents import Player, RandomAgent, GreedyAgent, MinimaxAgent
from chesslab.env import ChessEnv
from chesslab.game import describe_result, play_game

# classes not constructed yet
WHITE_PLAYER: type[Player] | None = MinimaxAgent
BLACK_PLAYER: type[Player] | None = MinimaxAgent
MAX_PLIES: int | None = None
USE_GUI = False


def main() -> None:
    # constructed classes
    white = WHITE_PLAYER() if WHITE_PLAYER is not None else None
    black = BLACK_PLAYER() if BLACK_PLAYER is not None else None
    env = ChessEnv(max_plies=MAX_PLIES)

    if not USE_GUI: # headless game
        if white is None or black is None:
            raise ValueError("Headless games require two agent players")
        board = play_game(white, black, env)
    else:
        # Imported here so headless runs don't load pygame at all.
        from chesslab.gui import ChessWindow

        board = ChessWindow(white, black, env).run()

    white_name = white.name if white else "You"
    black_name = black.name if black else "You"
    print(
        f"{white_name} (white) vs {black_name} (black): "
        f"{describe_result(board)} after {board.ply()} half-moves"
    )


if __name__ == "__main__":
    main()
