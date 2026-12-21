# Algorithmic Chess Lab

Algorithmic Chess Lab is a Python environment for defining, evaluating, and playing against algorithmic chess agents. It extends earlier work on algorithmic agents described in [An Evolutionary Framework... for Comparison of Advanced Minimax, Q-Learning and MCTS](https://arxiv.org/abs/2405.16595) to the game of chess.

The project aims to support configurable agent-versus-agent matches,
human-versus-agent play, and custom agent implementations.

## 📋 Core Components

- Chess environment backed by python-chess
- Pygame frontend for human-versus-agent play and watching agents
- Headless agent-versus-agent games
- Random, Greedy, Minimax (with optional alpha-beta pruning), and MCTS agents
- Validated agent and game configs
- Sequential round-robin parameter sweeps with CSV traces and JSON win summaries

## Documentation

| Guide | Covers |
| --- | --- |
| [Environment variables setup](docs/setup.md) | Optional LLM endpoint, model, and authentication setup |
| [Agent configuration](docs/agent-configuration.md) | Defaults, parameters, `make_config`, `AgentSetup`, and seeds |
| [Playing games](docs/playing-games.md) | GUI controls, human and agent setups, headless games, and move limits |
| [Tournaments](docs/tournaments.md) | Parameter grids, round-robin pairings, saved results, and failure handling |

## 💡 Potential Improvements

Ideas for future exploration; not currently planned.

- a few tests
- LLM based
- MCTS Enhancements: hyperparameter tweaking, look at most visted node for final selection, Generate legal moves lazily, avoid copying the legal-move list during expansion, move invariant calculations outside the child loop, investigate board-history copying while preserving repetition detection
- docs for mcts changes
- readme for results, complexity of chess

- More agents based on: VLA model, Decision model
- AlphaGo implimentation based on mcts with policy and reward network.
- Minimax Enhancements: Move ordering

## 📂 Project Structure

```text
algorithmic-chess-lab/
├── app/
│   ├── main.py                 # Single-game launcher
│   └── tournament.py           # Saved tournament launcher
├── docs/                       # Detailed usage guides
├── eval/                       # Local tournament results (ignored by Git)
├── chesslab/                   # Python package
│   ├── agents/                 # Player base class and built-in agents
│   ├── common/                 # Configs, agent setups, and shared scoring
│   ├── env/
│   │   ├── chess_env.py        # Chess rules interface and move limits
│   │   ├── game.py             # Headless game loop and result description
│   │   └── gui.py              # Pygame frontend
│   ├── __init__.py             # Public package interface
│   └── tournament.py           # Grid expansion, pairings, and result saving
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

### Play a game

Start the GUI example (human White versus MCTS Black):

```powershell
uv run python -m app.main
```

Change players and `game_config` in [app/main.py](app/main.py). A player is
an `AgentSetup`, or `None` for a human. See [Playing games](docs/playing-games.md)
for GUI controls and complete headless examples, and
[Agent configuration](docs/agent-configuration.md) for available settings.

### Run a tournament

Edit the grids, seeds, and move limit in [app/tournament.py](app/tournament.py),
then run:

```powershell
uv run python -m app.tournament
```

The current example plays six games between four setups, printing each result.
Files are saved under `eval/dd_mm_yyyy_hh_mm/`: a per-game `trace.csv` and a final
`aggregate.json` containing win counts and winners. Existing runs are never
overwritten. See [Tournaments](docs/tournaments.md) for grid examples, result
formats, move-limit behaviour, and error handling.

## 🛠️ Development

Run the configured checks with:

```powershell
uv run ruff check .
uv run ruff format --check .
uv run pytest
```