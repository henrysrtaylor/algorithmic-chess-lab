"""Configuration for running a single game."""

from dataclasses import dataclass, field

from chesslab.agents import Player, RandomAgent


@dataclass
class GameConfig:
    """Configured agent instances, or None for a human player."""

    white: Player | None = None
    black: Player | None = field(default_factory=RandomAgent)
    max_plies: int | None = None
    use_gui: bool = True

    def __post_init__(self) -> None:
        for name, player in (("white", self.white), ("black", self.black)):
            if player is not None and not isinstance(player, Player):
                raise TypeError(f"{name} must be a Player instance or None")
        if not isinstance(self.use_gui, bool):
            raise TypeError("use_gui must be a bool")
        if self.max_plies is not None:
            if type(self.max_plies) is not int:
                raise TypeError("max_plies must be an int or None")
            if self.max_plies <= 0:
                raise ValueError("max_plies must be positive")
        if not self.use_gui and (self.white is None or self.black is None):
            raise ValueError("Headless games require two agent players")
