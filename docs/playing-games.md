# Playing games

[Back to README](../README.md) | [Agent configuration](agent-configuration.md) |
[Tournaments](tournaments.md)

Run commands from the repository root in your shell:

```powershell
uv run python -m app.main
```

Edit [app/main.py](../app/main.py) to change the launcher's players and
`game_config`. The current example is human White against MCTS Black, using
a one-second search budget and a ten-ply rollout limit.

## Game settings

[GameConfig](../chesslab/common/gameconfig.py) describes a single game:

| Setting | Meaning | Default |
| --- | --- | --- |
| `white` | White's `AgentSetup`, or `None` for a human | `None` |
| `black` | Black's `AgentSetup`, or `None` for a human | Random setup |
| `max_plies` | Positive integer half-move limit, or `None` for no cap | `None` |
| `use_gui` | Show the Pygame window | `True` |

These are the defaults of `GameConfig()` itself. The executable launcher supplies
its own `game_config`, currently with `max_plies=200` and `use_gui=True`.
Change those values in the `GameConfig(...)` call; the separate module-level
`max_plies` and `use_gui` variables are not currently passed into that call.

## Human versus agent

Set either side to `None` for human control:

```python
from app.main import main
from chesslab.common.agentconfig import make_config
from chesslab.common.agentsetup import AgentSetup
from chesslab.common.gameconfig import GameConfig

main(
    GameConfig(
        white=None,
        black=AgentSetup("mcts-black", make_config("mcts", time_s=1)),
        max_plies=200,
        use_gui=True,
    )
)
```

To play Black, swap the human and agent setups. Both sides can be `None` for
two humans sharing the window, or both can be agents to watch a match.

### Window controls

- Click one of your pieces, then its destination square.
- Only legal moves are applied.
- Click the selected piece again to deselect it.
- When a pawn promotes, choose a piece from the promotion picker.
- Close the window to return to the terminal. Closing early leaves the game
  unfinished.

Agents play automatically on their turns. There is a short display delay between
agent moves in addition to the agent's own search time.

## Agent versus agent without a window

Headless games require two agent setups:

```python
from app.main import main
from chesslab.common.agentconfig import make_config
from chesslab.common.agentsetup import AgentSetup
from chesslab.common.gameconfig import GameConfig

main(
    GameConfig(
        white=AgentSetup("minimax-depth-2", make_config("minimax", depth=2)),
        black=AgentSetup("random-black", make_config("random")),
        max_plies=200,
        use_gui=False,
    )
)
```

The launcher creates fresh agents, runs the game, and prints its result and
half-move count. A single game does not automatically write tournament files;
use the [tournament runner](tournaments.md) for saved comparisons.

## Plies, move limits, and draws

A **ply** is one player's move; **plies** is its plural. White playing `e4`
is one ply. The sequence `1. e4 e5` is two plies, or one full move.

- `max_plies=200` allows 100 full moves.
- `max_plies=300` allows 150 full moves.
- `max_plies=None` removes the artificial game-length cap for single games.

Reaching the cap without a rule-based ending leaves the game **unfinished**,
not drawn. Its result is `*`. If the final allowed move also produces checkmate
or an automatic draw, that actual outcome takes precedence.

The environment uses automatic endings such as checkmate, stalemate, insufficient
material, fivefold repetition, and the 75-move rule. Claimable threefold-repetition
and 50-move-rule draws are not automatically claimed.

## Running from VS Code

The `>>>` prompt means you are inside Python, not PowerShell. Shell commands
such as `uv run ...` or `& ...` cannot be entered there. Run `exit()` first,
then enter the command in the terminal.

If you prefer the existing virtual environment directly:

```powershell
.\.venv\Scripts\python.exe -m app.main
```
