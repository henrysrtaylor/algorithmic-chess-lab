"""Configure parameter grids and run a saved, headless tournament."""

from chesslab.tournament import expand_setups, save_tournament


# Round robin tournament
def main() -> None:
    agent_seed = 37
    tournament_seed = 37
    max_plies = 300

    # if parameter obmitted, grid uses default in config settings
    setups = expand_setups(
        {
            "random": {},
            "minimax": {"depth": [1, 2]},
            "mcts": {"time_s": [1], "max_rollout": [4]},
        },
        agent_seed=agent_seed,
    )
    run_directory = save_tournament(
        setups,
        max_plies=max_plies,
        tournament_seed=tournament_seed,
    )
    print(f"Tournament saved to {run_directory}")


if __name__ == "__main__":
    main()
