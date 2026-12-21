"""Application entry point: configure the players and start a game."""

from chesslab import ChessEnv, describe_result, play_game
from chesslab.common.agentconfig import AgentConfig, make_config
from chesslab.common.agentsetup import AgentSetup
from chesslab.common.gameconfig import GameConfig


def main(config: GameConfig | None = None) -> None:
    if config is None:
        config = GameConfig()
    if not isinstance(config, GameConfig):
        raise TypeError("config must be a GameConfig")

    # if white or black is None, this means human
    white = config.white.create_agent() if config.white is not None else None
    black = config.black.create_agent() if config.black is not None else None
    env = ChessEnv(max_plies=config.max_plies)

    if not config.use_gui:  # headless game
        if white is None or black is None:
            raise ValueError("Headless games require two agent players")
        board = play_game(white, black, env)
    else:
        # Imported here so headless runs don't load pygame at all.
        from chesslab import ChessWindow

        board = ChessWindow(white, black, env).run()

    white_name = white.name if white else "You"
    black_name = black.name if black else "You"
    print(
        f"{white_name} (white) vs {black_name} (black): "
        f"{describe_result(board)} after {board.ply()} half-moves"
    )


# None if human
white_config: AgentConfig | None = None
black_config: AgentConfig = make_config("minimax", pruning=True, move_ordering=True, depth=5)
max_plies: int | None = None
use_gui: bool = True

white_setup: AgentSetup | None = (
    AgentSetup("black_player", white_config) if white_config is not None else None
)
black_setup: AgentSetup | None = (
    AgentSetup("white_player", black_config) if black_config is not None else None
)

game_config: GameConfig = GameConfig(
    white=white_setup,
    black=black_setup,
    max_plies=max_plies,
    use_gui=use_gui,
)

if __name__ == "__main__":
    main(game_config)
