# Algorithmic Chess Lab

Algorithmic Chess Lab is a Python environment for defining, evaluating, and
playing against algorithmic chess agents. It extends earlier work on
algorithmic agents described in
[An Evolutionary Framework for Connect-4 as Test-Bed for Comparison of
Advanced Minimax, Q-Learning and MCTS](https://arxiv.org/abs/2405.16595) to the game of chess.

The project aims to support configurable agent-versus-agent matches,
human-versus-agent play, and custom agent implementations.

## 📋 Core Components

- Implement the core chess environment
- Impliment pygame frontend to play agents
- Support agent-versus-agent matches
- Support interactive human-versus-agent play
- Provide built-in `RandomAgent`, `GreedyAgent`, and `MinimaxAgent` classes
- Enhancements: Minimax (alpha beta pruning)

## 💡 Potential Improvements

Ideas for future exploration; not currently planned.

- a few tests
- More agents (LLM, VLA model, Decision model)
- Script to run multiple games and record results
- AlphaGo implimentation based on mcts with policy and reward network.
- Minimax Enhancements: Move ordering
- MCTS Enhancements: hyperparameter tweaking, look at most visted node for final selection, Generate legal moves lazily, avoid copying the legal-move list during expansion, move invariant calculations outside the child loop, investigate board-history copying while preserving repetition detection

## 📂 Project Structure

```text
algorithmic-chess-lab/
├── docs/                       # Project documentation
├── chesslab/                   # Python package
│   ├── agents/                 # Chess-playing agents
│   │   ├── __init__.py         # Exports Player and the built-in agents
│   │   ├── base.py             # Player base class every agent inherits from
│   │   ├── greedy_agent.py     # GreedyAgent: maximizes immediate reward
│   │   ├── minimax_agent.py    # MinimaxAgent: minimax search in progress
│   │   └── random_agent.py     # RandomAgent: plays random legal moves
│   ├── env/                    # Backend: the chess environment
│   │   ├── __init__.py         # Exports ChessEnv and StepResult
│   │   └── chess_env.py        # ChessEnv: reset, step, legal moves, max plies
│   ├── __init__.py             # Public package interface
│   ├── game.py                 # Headless game loop and result description
│   ├── gui.py                  # Pygame front end: play or watch in a window
│   └── main.py                 # Application entry point (command-line options)
├── .gitignore                  # Git ignore rules
├── LICENSE                     # Project license
├── pyproject.toml              # Project and tool configuration
├── README.md                   # Project documentation
└── uv.lock                     # Locked dependency versions
```

## 🚀 Getting Started

### Prerequisites

You need:

- Python 3.12 or later
- Git
- [uv](https://docs.astral.sh/uv/)

Install uv on Windows:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Install uv on Linux or macOS:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### Clone the Repository

```powershell
git clone https://github.com/henrysrtaylor/algorithmic-chess-lab.git
cd algorithmic-chess-lab
```

### Install Dependencies

From the project root, create or update the local virtual environment and
install the project dependencies:

```powershell
uv sync
```

### Configure a game

Pass a `GameConfig` to `main` in `app/main.py`. Use `None` for a human player
or an `AgentSetup` with its typed configuration. `GameConfig()` defaults to human
White versus Random Black, with the GUI enabled and no move limit. The launcher
example selects MCTS Black instead.

Minimax uses a typed configuration with defaults of depth 4, pruning enabled,
and random seed 37:

```python
from chesslab.agents import MinimaxAgent
from chesslab.common.agentconfig import MinimaxConfig

agent = MinimaxAgent(MinimaxConfig(depth=3, pruning=True, seed=42))
```

Calling `MinimaxAgent()` uses the defaults. Custom configuration replaces the old constructor
arguments; for example, use `MinimaxAgent(MinimaxConfig(depth=3))` instead of
`MinimaxAgent(depth=3)`. The seed initializes the agent's random generator;
current minimax move selection is deterministic and does not use it.

The other agents also accept typed configurations:

```python
from chesslab.agents import GreedyAgent, MctsAgent, RandomAgent
from chesslab.common.agentconfig import GreedyConfig, MctsConfig, RandomConfig

mcts = MctsAgent(MctsConfig(time_s=5, max_rollout=10, exploration_parameter=0.5, seed=42))
random_agent = RandomAgent(RandomConfig(seed=42))
greedy = GreedyAgent(GreedyConfig(seed=42))
```

MCTS uses its own random generator, shared across its move searches, with an
optional seed (default `37`; pass `None` for an unfixed seed). All agent configs
default to seed 37. A seed reproduces random choices for the same
search history and iteration count; wall-clock budgets can still produce
different results because the number of completed iterations can vary.

```python
from chesslab.common.gameconfig import GameConfig
from app.main import main
from chesslab.common.agentconfig import MinimaxConfig, RandomConfig
from chesslab.common.agentsetup import AgentSetup

main(
    GameConfig(
        white=AgentSetup("minimax-depth-3", MinimaxConfig(depth=3)),
        black=AgentSetup("random", RandomConfig(seed=42)),
        max_plies=200,
        use_gui=False,
    )
)
```

`AgentSetup` creates the appropriate fresh agent directly from its config for
each game. It is shared by the launcher and tournaments; setup IDs must be unique
within a tournament.

To select a config by name instead of importing its class, use `make_config`:

```python
from chesslab.common.agentconfig import make_config

parameters = {"time_s": 5, "max_rollout": 10}
black_config = make_config("mcts", **parameters)
black_setup = AgentSetup("black_player", black_config)
```

You can also pass settings directly, e.g. `make_config("minimax", depth=3)`.
Supported names are `random`, `greedy`, `minimax`, and `mcts`. Omitted settings
retain their defaults; invalid settings and unknown names raise errors. Tournament
grids use this same function.

Headless games require two agents. The move limit must be a positive number
of half-moves, or `None` for no limit. With the GUI enabled, either player can
be `None` for human control.

To start the default GUI game from the project root:

```powershell
uv run python -m app.main
```

## 🛠️ Development

### Tournament core

To run a saved tournament, edit the parameter grids, seeds, and move limit in
`app/tournament.py`, then run from the project root:

```powershell
uv run python -m app.tournament
```

The example creates five setups (one Random, two Minimax, and two MCTS), playing
ten games. After each game is saved, it prints the pairing, result, termination,
plies, and elapsed seconds (plus error details if it fails). It prints the
results folder when finished.

Parameter grids can be expanded into setups and run sequentially without a GUI:

```python
from chesslab.tournament import expand_setups, run_tournament

setups = expand_setups({
    "random": {},
    "minimax": {"depth": range(1, 3), "pruning": [True, False]},
}, agent_seed=37)

for result in run_tournament(setups, max_plies=200, tournament_seed=37):
    print(result)
```

Each setup plays every other setup once, including configurations of the same
algorithm. Colours use a separate seeded coin flip; agents and environments are
fresh for every game. Parameter lists must be nonempty and configurations unique.

To save a trace instead of consuming results yourself:

```python
from chesslab.tournament import save_tournament

run_directory = save_tournament(setups, max_plies=200, tournament_seed=37)
print(run_directory)
```

This creates `eval/dd_mm_yyyy_hh_mm/trace.csv` in the repository, using local time.
An existing run directory is never overwritten. Each row is flushed after its
game and includes both setup IDs, algorithm names, complete configs (including
agent seeds), tournament seed, move limit, result, termination, half-move count,
elapsed seconds, and any game error. Configs are JSON within CSV cells.
Move-limit finishes remain unfinished (`*`), not draws. If a game fails, its
error row is saved and the exception is raised, stopping the tournament while
preserving earlier rows. On successful completion, `aggregate.json` saves win
counts per setup and the setup IDs with the most wins, preserving ties. If nobody
wins, the winners list is empty. Draws and unfinished games do not add wins.
A failed tournament does not write an aggregate; full configs remain in the CSV.
Generated results are ignored by Git.

Run the configured checks with:

```powershell
uv run ruff check .
uv run ruff format --check .
uv run pytest
```