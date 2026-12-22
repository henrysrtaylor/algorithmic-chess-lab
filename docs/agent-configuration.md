# Agent configuration

[Back to README](../README.md) | [Playing games](playing-games.md) |
[Tournaments](tournaments.md)

Agent settings live in [agentconfig.py](../chesslab/common/agentconfig.py).
Each algorithm has a config dataclass that supplies defaults and validates
settings when constructed.

## Built-in agents and defaults

| Name | Config | Default settings |
| --- | --- | --- |
| `random` | `RandomConfig` | `seed=37` |
| `greedy` | `GreedyConfig` | `seed=37` |
| `minimax` | `MinimaxConfig` | `depth=5`, `pruning=True`, `move_ordering=True`, `seed=37` |
| `mcts` | `MctsConfig` | `time_s=5`, `max_rollout=10`, `exploration_parameter=2`, `seed=37` |

- **Random** chooses a legal move randomly.
- **Greedy** evaluates the immediate result of each move and breaks ties randomly.
- **Minimax** searches ahead, optionally using alpha-beta pruning and move ordering.
- **MCTS** searches within a time budget using tree exploration and random rollouts.

### Minimax settings

- `depth`: positive integer search depth in plies. Greater depths cost more time.
- `pruning`: Boolean enabling alpha-beta pruning.
- `move_ordering`: Boolean enabling heuristic move ordering to help alpha-beta
  pruning find cutoffs earlier.
- `seed`: integer or `None`. Minimax currently selects moves deterministically;
  its random generator is initialized but not used in move selection.

### MCTS settings

- `time_s`: positive integer time budget per move, in seconds. Use `1`, not `0.1`;
  fractional seconds are not accepted.
- `max_rollout`: non-negative integer limit on random rollout plies. This is not
  the tree depth or the overall game limit. Zero skips random rollout moves.
- `exploration_parameter`: finite, non-negative number controlling the exploration
  term in tree selection.
- `decisive_moves`: Boolean, defaults to `True`. Set it to `False` to skip
  the mate-in-one check before search.
- `seed`: integer or `None` for the agent's random generator.

Random and Greedy only expose `seed`.

## Create a config by name

Use `make_config` when selecting algorithms through names or dictionaries:

```python
from chesslab.common.agentconfig import make_config

config = make_config("minimax", depth=2)
```

Only `depth` changes here; `pruning=True` and `seed=37` remain at their defaults.
Names are lowercase: `random`, `greedy`, `minimax`, and `mcts`.

A settings dictionary can be unpacked into keyword arguments:

```python
parameters = {"time_s": 1, "max_rollout": 4}
config = make_config("mcts", **parameters)
```

Unknown algorithms raise `ValueError`. Unknown parameters, incorrect types, and
out-of-range values are rejected rather than silently ignored.

## Create a config directly

You can also import the config class and pass it directly to its agent:

```python
from chesslab.agents import MinimaxAgent, MctsAgent
from chesslab.common.agentconfig import MinimaxConfig, MctsConfig

minimax = MinimaxAgent(MinimaxConfig(depth=2, pruning=True))
mcts = MctsAgent(MctsConfig(time_s=1, max_rollout=4))
```

Calling an agent without a config, such as `MinimaxAgent()`, uses that agent's
default config. Constructor settings belong in the config, not directly on the
agent: use `MinimaxAgent(MinimaxConfig(depth=2))`, not `MinimaxAgent(depth=2)`.

## Name a setup for games and tournaments

[AgentSetup](../chesslab/common/agentsetup.py) combines an identifier with a
config:

```python
from chesslab.common.agentconfig import make_config
from chesslab.common.agentsetup import AgentSetup

config = make_config("minimax", depth=2)
setup = AgentSetup("minimax-depth-2", config)
```

This describes an agent; it is not a running agent instance. The game launcher
and tournament runner call `setup.create_agent()` when starting a game, so each
game gets a fresh agent. Setup IDs must be nonempty and unique within a tournament.

## Seeds and reproducibility

All configs default to `seed=37`. Use another integer to change random choices,
or `None` to avoid fixing the seed.

Each agent owns its random generator rather than changing global randomness.
MCTS shares its generator across successive move searches within a game.
Reproducibility still depends on the same sequence of operations: a fixed seed
does not make time-bounded MCTS fully deterministic, because the number of search
iterations completed within the budget can vary.

Tournaments use a separate `tournament_seed` for colour assignment. Their
`agent_seed` is applied to every expanded config; it is not a grid parameter.
