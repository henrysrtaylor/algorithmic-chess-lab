"""Parameter sweeps and sequential, headless tournament games."""

import random
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from itertools import combinations, product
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


def run_tournament(
    setups: list[AgentSetup],
    *,
    max_plies: int,
    tournament_seed: int = 37,
) -> Iterator[GameResult]:
    """Play each pair once, yielding results immediately for saving."""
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

    rng = random.Random(tournament_seed)
    # combinations produces unique pairs of setups
    for game_id, (first, second) in enumerate(combinations(setups, 2), start=1):
        # getrandbits produces 0,1 randomly - coin flip
        if rng.getrandbits(1):
            white, black = first, second
        else:
            white, black = second, first

        white_agent = white.create_agent()
        black_agent = black.create_agent()
        env = ChessEnv(max_plies=max_plies)

        start = perf_counter()
        board = play_game(white_agent, black_agent, env)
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
