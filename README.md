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
or a constructed agent with its typed configuration. Defaults are human White
versus MCTS Black, with the GUI enabled and no move limit.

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
from chesslab.agents import MinimaxAgent, RandomAgent
from chesslab.common.agentconfig import MinimaxConfig, RandomConfig

main(
    GameConfig(
        white=MinimaxAgent(MinimaxConfig(depth=3)),
        black=RandomAgent(RandomConfig(seed=42)),
        max_plies=200,
        use_gui=False,
    )
)
```

Headless games require two agents. The move limit must be a positive number
of half-moves, or `None` for no limit. With the GUI enabled, either player can
be `None` for human control.

To start the default GUI game from the project root:

```powershell
uv run python -m app.main
```

## 🛠️ Development

Run the configured checks with:

```powershell
uv run ruff check .
uv run ruff format --check .
uv run pytest
```