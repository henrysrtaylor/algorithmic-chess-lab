"""Application entry point: configure the players and start a game."""

from chesslab import ChessEnv, describe_result, play_game
from chesslab.agents import MctsAgent
from chesslab.common.agentconfig import MctsConfig
from chesslab.common.gameconfig import GameConfig


def main(config: GameConfig | None = None) -> None:
    if config is None:
        config = GameConfig()
    if not isinstance(config, GameConfig):
        raise TypeError("config must be a GameConfig")
    white = config.white
    black = config.black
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


mcts_config: MctsConfig = MctsConfig(time_s=5, max_rollout=10)
mcts_agent: MctsAgent = MctsAgent(mcts_config)
max_plies: int | None = None
use_gui: bool = True

game_config: GameConfig = GameConfig(
    white=None,
    black=mcts_agent,
    max_plies=200,
    use_gui=True,
)

if __name__ == "__main__":
    main(game_config)
