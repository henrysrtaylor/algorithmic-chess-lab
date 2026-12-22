"""Parameter sweeps and sequential, headless tournament games.

save_tournament(setups, ...)
    │
    ├─ Creates the output folder and CSV
    │
    └─ Loops over run_tournament(...)
           ├─ Plays one game
           ├─ Yields its result → saved to CSV
           ├─ Plays the next game
           └─ Repeats until all pairs have played
"""

import csv
import json
import random
from collections.abc import Iterable, Iterator
from dataclasses import asdict, dataclass
from datetime import datetime
from itertools import combinations, product
from pathlib import Path
from time import perf_counter

from chesslab.common.agentconfig import AgentConfig, make_config
from chesslab.common.agentsetup import AgentSetup
from chesslab.env import ChessEnv
from chesslab.env.game import play_game


@dataclass(frozen=True)
class GameResult:
    """Objective result; a move-limit finish remains unfinished, not a draw."""

    game_id: int
    white: AgentSetup
    black: AgentSetup
    result: str
    termination: str
    plies: int
    elapsed_seconds: float
    error: str = ""


class TournamentGameError(RuntimeError):
    """A failed game with the pairing details needed to save its trace."""

    def __init__(self, result: GameResult) -> None:
        self.result = result
        super().__init__(f"Game {result.game_id} failed: {result.error}")


def expand_setups(
    grids: dict[str, dict[str, Iterable[int | float | None]]],
    *,
    agent_seed: int | None = 37,
) -> list[AgentSetup]:
    """Create one setup for every combination of each algorithm's parameters.
    grids = {
        "minimax": {
            "depth": range(1, 3),
            "pruning": [True, False],
        }
    }
    Iterable is list, yuples, ranges etc
    """
    setups: list[AgentSetup] = []

    # for each algorithm such as minimax
    for algorithm, parameter_grid in grids.items():
        if "seed" in parameter_grid:
            raise ValueError("Set agent_seed separately; seed is not a sweep parameter")

        # examples
        # parameter_names = ["depth", "pruning"]
        # parameter_options = [[1, 2],[True, False],]
        parameter_names = list(parameter_grid)
        parameter_options = [list(options) for options in parameter_grid.values()]
        if any(not options for options in parameter_options):
            raise ValueError(f"{algorithm} parameter lists must not be empty")

        seen_configs: list[AgentConfig] = []
        # product produces every combination from each list
        # product(A, B) returns the same as: ((x,y) for x in A for y in B)
        # * passes the two lists as separate arguments—equivalent to:
        for index, combination in enumerate(product(*parameter_options), start=1):
            # settings/ zip zips parameter name with the combination
            # combination = (1, False)
            # settings = {"depth": 1, "pruning": False,}
            settings = dict(zip(parameter_names, combination, strict=True))
            if algorithm != "llm":
                settings["seed"] = agent_seed
            # make_config("minimax", **settings) ==
            #   make_config("minimax", depth=1, pruning=False, seed=37)
            config = make_config(algorithm, **settings)

            if config in seen_configs:
                raise ValueError(f"Duplicate configuration for {algorithm}")
            seen_configs.append(config)

            setup_id = f"{algorithm}-{index}"
            setups.append(AgentSetup(setup_id, config))

    return setups


def _validate_tournament(
    setups: list[AgentSetup],
    max_plies: int,
    tournament_seed: int,
) -> None:
    if type(max_plies) is not int:
        raise TypeError("max_plies must be an int")
    if max_plies <= 0:
        raise ValueError("max_plies must be positive")
    if type(tournament_seed) is not int:
        raise TypeError("tournament_seed must be an int")
    if len(setups) < 2:
        raise ValueError("A tournament requires at least two setups")
    if len({setup.setup_id for setup in setups}) != len(setups):
        raise ValueError("Setup IDs must be unique")


def run_tournament(
    setups: list[AgentSetup],
    *,
    max_plies: int,
    tournament_seed: int = 37,
) -> Iterator[GameResult]:
    """Play each pair once, yielding results immediately for saving."""
    _validate_tournament(setups, max_plies, tournament_seed)
    rng = random.Random(tournament_seed)
    # combinations produces unique pairs of setups
    for game_id, (first, second) in enumerate(combinations(setups, 2), start=1):
        # getrandbits produces 0,1 randomly - coin flip
        if rng.getrandbits(1):
            white, black = first, second
        else:
            white, black = second, first

        env = ChessEnv(max_plies=max_plies)
        start = perf_counter()
        try:
            white_agent = white.create_agent()
            black_agent = black.create_agent()
            board = play_game(white_agent, black_agent, env)
        except Exception as error:
            failed_game = GameResult(
                game_id=game_id,
                white=white,
                black=black,
                result="error",
                termination="error",
                plies=env.board.ply(),
                elapsed_seconds=perf_counter() - start,
                error=f"{type(error).__name__}: {error}",
            )
            raise TournamentGameError(failed_game) from error
        elapsed = perf_counter() - start

        outcome = board.outcome()
        if outcome is None:
            result = "*"
            termination = "max_plies"
        else:
            result = outcome.result()
            termination = outcome.termination.name.lower()

        # we yield as it allows us to save games as they finish
        yield GameResult(
            game_id=game_id,
            white=white,
            black=black,
            result=result,
            termination=termination,
            plies=board.ply(),
            elapsed_seconds=elapsed,
        )


def save_tournament(
    setups: list[AgentSetup],
    *,
    max_plies: int,
    tournament_seed: int = 37,
    output_root: Path | None = None,
) -> Path:
    """Save each game's trace and final win counts in eval/<local timestamp>/."""
    _validate_tournament(setups, max_plies, tournament_seed)
    if output_root is None:
        output_root = Path(__file__).resolve().parent.parent / "eval"
    run_directory = output_root / datetime.now().strftime("%d_%m_%Y_%H_%M")
    run_directory.mkdir(parents=True, exist_ok=False)
    wins = {setup.setup_id: 0 for setup in setups}

    fields = [
        "game_id",
        "white_algorithm",
        "white_setup_id",
        "white_config",
        "black_algorithm",
        "black_setup_id",
        "black_config",
        "tournament_seed",
        "max_plies",
        "result",
        "termination",
        "plies",
        "elapsed_seconds",
        "error",
    ]
    # "x" means create a new file, but fail if it already exists.
    with (run_directory / "trace.csv").open("x", newline="", encoding="utf-8") as trace:
        writer = csv.DictWriter(trace, fieldnames=fields)
        writer.writeheader()
        trace.flush()

        def write_game(game: GameResult) -> None:
            writer.writerow(
                {
                    "game_id": game.game_id,
                    "white_algorithm": type(game.white.config)
                    .__name__.removesuffix("Config")
                    .lower(),
                    "white_setup_id": game.white.setup_id,
                    "white_config": json.dumps(
                        asdict(game.white.config), sort_keys=True
                    ),
                    "black_algorithm": type(game.black.config)
                    .__name__.removesuffix("Config")
                    .lower(),
                    "black_setup_id": game.black.setup_id,
                    "black_config": json.dumps(
                        asdict(game.black.config), sort_keys=True
                    ),
                    "tournament_seed": tournament_seed,
                    "max_plies": max_plies,
                    "result": game.result,
                    "termination": game.termination,
                    "plies": game.plies,
                    "elapsed_seconds": game.elapsed_seconds,
                    "error": game.error,
                }
            )
            trace.flush()
            print(
                f"Game {game.game_id}: {game.white.setup_id} (White) vs "
                f"{game.black.setup_id} (Black): {game.result} "
                f"({game.termination}), {game.plies} plies, "
                f"{game.elapsed_seconds:.2f}s"
                + (f" - {game.error}" if game.error else ""),
                flush=True,
            )

        try:
            for game in run_tournament(
                setups, max_plies=max_plies, tournament_seed=tournament_seed
            ):
                write_game(game)
                if game.result == "1-0":
                    wins[game.white.setup_id] += 1
                elif game.result == "0-1":
                    wins[game.black.setup_id] += 1
        except TournamentGameError as error:
            write_game(error.result)
            raise

    most_wins = max(wins.values())
    winners = [
        setup_id for setup_id, count in wins.items() if count == most_wins and count > 0
    ]
    summary = {"wins": wins, "winners": winners}
    with (run_directory / "aggregate.json").open("x", encoding="utf-8") as file:
        json.dump(summary, file, indent=2)

    return run_directory
