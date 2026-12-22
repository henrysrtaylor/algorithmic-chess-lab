# Tournaments

[Back to README](../README.md) | [Agent configuration](agent-configuration.md) |
[Playing games](playing-games.md)

## Start a tournament

In [app/tournament.py](../app/tournament.py), add or remove algorithm names in
the dictionary passed to `expand_setups`. Use an empty dictionary for an
agent's defaults, or list the values you want to compare. Set the move limit
and seeds in the launcher. To include `llm`, complete the optional
[LLM setup](setup.md) first; those games use the configured endpoint.

Run from the repository root:

```powershell
uv run python -m app.tournament
```

After each game is saved, the terminal shows the pairing, result, termination,
plies, and elapsed seconds. The results folder is printed when the tournament
finishes.

## Parameter grids

`expand_setups` creates a setup for every combination of parameter options:

```python
from chesslab.tournament import expand_setups

setups = expand_setups(
    {
        "random": {},
        "minimax": {"depth": [1, 2], "pruning": [True, False]},
        "mcts": {"time_s": [1], "max_rollout": [4, 10]},
    },
    agent_seed=37,
)
```

This creates seven setups: one Random, four Minimax, and two MCTS.
For Minimax, the combinations are:

| Depth | Pruning |
| --- | --- |
| 1 | `True` |
| 1 | `False` |
| 2 | `True` |
| 2 | `False` |

Lists, tuples, and ranges can supply options. For example, `range(1, 3)` gives
depths 1 and 2. Each parameter needs an iterable of options, even if it has only
one value: use `"time_s": [1]`, not `"time_s": 1`.

Omitted parameters retain their [config defaults](agent-configuration.md).
An empty grid such as `"random": {}` creates one default setup. `agent_seed`
overrides the seed for local agents; do not put `seed` inside a grid. The LLM
agent does not expose a seed.
Empty option lists, duplicate configurations, and invalid settings are rejected.

IDs are generated per algorithm, such as `minimax-1` and `minimax-2`.
Use the CSV configs to identify their settings; IDs describe positions in the
grid expansion, not rankings.

## Single round-robin format

Every setup plays every other setup once, including different configurations
of the same algorithm. A setup never plays itself.

For `n` setups, the number of games is:

```text
n * (n - 1) / 2
```

Four setups give six games; seven give 21. Adding parameter options can therefore
increase the runtime quickly.

A seeded coin flip assigns White and Black for each pairing. Colours are not
guaranteed to be balanced, and the pairing is not repeated with colours reversed.
This is a single round-robin, not a double round-robin.
Each game starts with fresh agents and a fresh environment.

## Seeds and game limits

- `agent_seed` defaults to `37` and initializes local agents' random generators.
  Pass `None` for unfixed agent seeds.
- `tournament_seed` defaults to `37` and separately controls colour assignment.
  It must be an integer.
- `max_plies` is required and must be a positive integer. Unlike single games,
  tournaments do not accept `None` as an unlimited setting.

A ply is one player's move: 300 plies means 150 full moves. Reaching the limit
does not award either side a win or count as a draw. Time-limited MCTS searches
can vary even with a fixed agent seed.

## Run and save

The launcher uses `save_tournament`:

```python
from chesslab.tournament import expand_setups, save_tournament

setups = expand_setups(
    {
        "random": {},
        "minimax": {"depth": [1, 2]},
    }
)
run_directory = save_tournament(
    setups,
    max_plies=300,
    tournament_seed=37,
)
print(run_directory)
```

`save_tournament` creates the output folder, consumes results from
`run_tournament`, and saves them as games finish. Call it once; you do not need
to call `run_tournament` separately.

To handle results yourself without automatic files or progress printing:

```python
from chesslab.tournament import run_tournament

for game in run_tournament(setups, max_plies=300, tournament_seed=37):
    print(game.white.setup_id, game.black.setup_id, game.result)
```

This runs another tournament, not a replay of saved results. The iterator plays
games as it is consumed; merely constructing it does not play all the games.

## Saved files

Results go under the repository's `eval` folder using local date and time:

```text
eval/
  dd_mm_yyyy_hh_mm/
    trace.csv
    aggregate.json
```

Run folders are named to the minute. Starting another saved tournament within
the same minute raises `FileExistsError` before gameplay rather than overwriting
the earlier run. The CSV and aggregate also use exclusive file creation.

To use another output root, pass `output_root=Path(...)` from `pathlib`.
Generated results are ignored by Git.

### Per-game trace

The CSV header and each game row are flushed immediately. Fields include:

| Fields | Contents |
| --- | --- |
| `game_id` | Sequential game number starting at 1 |
| `white_algorithm`, `black_algorithm` | Algorithm names |
| `white_setup_id`, `black_setup_id` | Setup identifiers |
| `white_config`, `black_config` | Full configs as JSON strings, including seeds |
| `tournament_seed`, `max_plies` | Run settings |
| `result`, `termination` | Outcome and reason for stopping |
| `plies`, `elapsed_seconds` | Game length and time, including agent creation |
| `error` | Error type and message, or an empty cell |

Results are:

| Result | Meaning |
| --- | --- |
| `1-0` | White wins |
| `0-1` | Black wins |
| `1/2-1/2` | Rule-based draw |
| `*` | Unfinished at `max_plies` |
| `error` | Game failed |

An actual rule-based outcome on the last allowed move takes precedence over
the move limit. Draw handling follows the [game environment](playing-games.md#plies-move-limits-and-draws).

### Win summary

After successful completion, `aggregate.json` contains win counts and the IDs
of all setups tied for the most wins:

```json
{
  "wins": {
    "random-1": 0,
    "minimax-1": 1,
    "minimax-2": 1
  },
  "winners": ["minimax-1", "minimax-2"]
}
```

Draws and unfinished games do not increase win counts. If no setup wins a game,
`winners` is empty. The summary does not calculate points, algorithm averages,
or strength ratings; full configuration details stay in the CSV.

## If a game fails

Agent-construction or gameplay exceptions stop the tournament:

1. The failed pairing is saved with result and termination `error`.
2. Its error details are printed.
3. The exception is raised; later pairings are not played.

Earlier trace rows are preserved. No aggregate is written for a failed tournament.
A draw or a move-limit finish is a normal result and does not stop later games.
