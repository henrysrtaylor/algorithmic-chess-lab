"""Configure parameter grids and run a saved, headless tournament."""

from chesslab.tournament import expand_setups, save_tournament


# Round robin tournament
def main() -> None:
    agent_seed = 37
    tournament_seed = 37
    max_plies = 300

    # Empty grids use each agent's default configuration.
    setups = expand_setups(
        {
            "random": {},
            "greedy": {},
            "minimax": {},
            "mcts": {},
            "llm": {},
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
