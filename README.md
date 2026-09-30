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

## 📈 Future Roadmap

- Define configurable reward functions
- Add built-in agents with different strategies
- Support agent-versus-agent matches
- Support interactive human-versus-agent play
- Document the custom agent interface
- Create an evolutionary evaluation type

## 📂 Project Structure

```text
algorithmic-chess-lab/
├── docs/                   # Project documentation
├── chesslab/           # Python package
│   ├── utils/              # Reusable helper modules
│   ├── __init__.py         # Public package interface
│   └── main.py             # Application entry point
├── .gitignore              # Git ignore rules
├── LICENSE                 # Project license
├── pyproject.toml          # Project and tool configuration
├── README.md               # Project documentation
└── uv.lock                 # Locked dependency versions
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

## 🛠️ Development

Run the configured checks with:

```powershell
uv run ruff check .
uv run ruff format --check .
uv run pytest
```