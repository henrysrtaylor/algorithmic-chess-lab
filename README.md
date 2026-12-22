# Algorithmic Chess Lab

Algorithmic Chess Lab is a Python environment for defining, evaluating, and playing against algorithmic chess agents. It extends earlier work on algorithmic agents described in [An Evolutionary Framework... for Comparison of Advanced Minimax, Q-Learning and MCTS](https://arxiv.org/abs/2405.16595) to the game of chess.

<img src="docs/images/demo.png" alt="demo" width="400">

The project supports configurable agent-versus-agent matches, human-versus-agent play, and custom agent implementations. Its lightweight engine and consistent formats make it easy to add, test, and compare new agents while enabling straightforward human play. Over time, new algorithms and agents can be introduced to establish fresh baselines and meaningful comparisons.

## 📜 Results

In a 10-game round robin, Minimax won all four of its games, followed by LLM
with three wins and MCTS with two. LLM then won twice and drew twice in four
color-swapped rematches against MCTS. MCTS fared worse than expected given its
performance in the earlier Connect 4 experiments. The settings were tuned
informally through human play, so these results are exploratory, not a
definitive ranking. See the [full results](docs/results.md) for settings, results and
discussion.

## 📋 Core Components

- Chess environment backed by python-chess
- Pygame frontend for human-versus-agent play and watching agents
- Headless agent-versus-agent games and tournaments with various hyperparameters.
- Random, Greedy, Minimax, LLM and MCTS agents
- Validated agent and game configs
- Sequential round-robin parameter sweeps with CSV traces and JSON win summaries

## Documentation

| Guide | Covers |
| --- | --- |
| [Setup](docs/setup.md) | Prerequisites, cloning, installation, and optional LLM configuration |
| [Agent configuration](docs/agent-configuration.md) | Defaults, parameters, `make_config`, `AgentSetup`, and seeds |
| [Algorithms](docs/algorithms.md) | How the built-in agents choose moves, including Minimax search and move ordering |
| [Playing games](docs/playing-games.md) | GUI controls, human and agent setups, headless games, and move limits |
| [Tournaments](docs/tournaments.md) | Parameter grids, round-robin pairings, saved results, and failure handling |
| [Results](docs/results.md) | Minimax move-ordering and LLM observations, experiments, and problems encountered |

## 💡 Potential Improvements

Ideas for future exploration; not currently planned.

- MCTS enhancements to deal with large search space: transposition reuse (reusing and sharing nodes, so tree is persistent between each choose_move call), deepen rollout to full simulation
- AlphaGo implimentation based on mcts with policy and value network.
- More agents: VLA model, Decision model, stockfish

## 📂 Project Structure

```text
algorithmic-chess-lab/
├── .github/
│   └── workflows/
│       └── ci.yml             # Automated lint and formatting checks
├── app/
│   ├── main.py                 # Single-game launcher
│   └── tournament.py           # Saved tournament launcher
├── docs/
│   ├── algorithms.md           # Built-in agent algorithms and Minimax search
│   ├── setup.md                # Installation and optional LLM setup
│   ├── agent-configuration.md  # Agent configs and setup factory
│   ├── playing-games.md        # GUI and headless games
│   ├── tournaments.md          # Parameter sweeps and saved results
│   └── results.md              # Experiment observations
├── eval/                       # Local tournament results (ignored by Git)
├── chesslab/                   # Python package
│   ├── agents/
│   │   ├── base.py             # Player interface
│   │   ├── random_agent.py     # Random legal moves
│   │   ├── greedy_agent.py     # Greedy material evaluation
│   │   ├── minimax_agent.py    # Minimax and alpha-beta pruning
│   │   ├── mcts_agent.py       # Monte Carlo tree search
│   │   ├── llm_agent.py        # Direct SDK calls and legal-move JSON output
│   │   └── experiment.py       # Experimental command-line launcher
│   ├── common/                 # Configs, agent setups, and shared scoring
│   ├── env/
│   │   ├── chess_env.py        # Chess rules interface and move limits
│   │   ├── game.py             # Headless game loop and result description
│   │   └── gui.py              # Pygame frontend
│   ├── __init__.py             # Public package interface
│   └── tournament.py           # Grid expansion, pairings, and result saving
├── .env.example                # Optional LLM environment template
├── .gitignore                  # Git ignore rules
├── LICENSE                     # Project license
├── pyproject.toml              # Project and tool configuration
├── README.md                   # Project documentation
└── uv.lock                     # Locked dependency versions
```

## 🚀 Getting Started

Follow [Setup](docs/setup.md) to install prerequisites, clone the repository,
and install dependencies. Environment variables and Azure authentication are
only needed when using the LLM agent.

### Play a game

The current example is human White versus LLM Black in the GUI. Complete the
[LLM setup](docs/setup.md#optional-llm-setup), or change `black_config` to
`make_config("random")` in [app/main.py](app/main.py) to play without an LLM host.
LLM moves make billable API requests.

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