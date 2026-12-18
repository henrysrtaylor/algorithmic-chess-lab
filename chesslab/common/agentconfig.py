"""Validated configuration for chess agents."""

from collections.abc import Callable
from dataclasses import dataclass
from math import isfinite


@dataclass
class MinimaxConfig:
    """Settings for minimax search."""

    depth: int = 4
    pruning: bool = True
    seed: int | None = 37

    def __post_init__(self) -> None:
        if type(self.depth) is not int:
            raise TypeError("depth must be an int")
        if self.depth <= 0:
            raise ValueError("depth must be positive")
        if not isinstance(self.pruning, bool):
            raise TypeError("pruning must be a bool")
        if self.seed is not None and type(self.seed) is not int:
            raise TypeError("seed must be an int or None")


@dataclass
class MctsConfig:
    """Settings for time-bounded MCTS search."""

    time_s: int = 5
    max_rollout: int = 10
    exploration_parameter: float = 2
    seed: int | None = 37

    def __post_init__(self) -> None:
        if type(self.time_s) is not int:
            raise TypeError("time_s must be an int")
        if self.time_s <= 0:
            raise ValueError("time_s must be positive")
        if type(self.max_rollout) is not int:
            raise TypeError("max_rollout must be an int")
        if self.max_rollout < 0:
            raise ValueError("max_rollout must be non-negative")
        if type(self.exploration_parameter) not in (int, float):
            raise TypeError("exploration_parameter must be an int or float")
        if not isfinite(self.exploration_parameter) or self.exploration_parameter < 0:
            raise ValueError("exploration_parameter must be finite and non-negative")
        if self.seed is not None and type(self.seed) is not int:
            raise TypeError("seed must be an int or None")


@dataclass
class RandomConfig:
    """Settings for random move selection."""

    seed: int | None = 37

    def __post_init__(self) -> None:
        if self.seed is not None and type(self.seed) is not int:
            raise TypeError("seed must be an int or None")


@dataclass
class GreedyConfig:
    """Settings for random tie-breaking in greedy move selection."""

    seed: int | None = 37

    def __post_init__(self) -> None:
        if self.seed is not None and type(self.seed) is not int:
            raise TypeError("seed must be an int or None")


type AgentConfig = RandomConfig | GreedyConfig | MinimaxConfig | MctsConfig

_CONFIG_TYPES: dict[str, Callable[..., AgentConfig]] = {
    "random": RandomConfig,
    "greedy": GreedyConfig,
    "minimax": MinimaxConfig,
    "mcts": MctsConfig,
}


def make_config(algorithm: str, **parameters: int | float | None) -> AgentConfig:
    """Construct a validated config from an algorithm name and keyword settings."""
    if algorithm not in _CONFIG_TYPES:
        raise ValueError(f"Unknown algorithm: {algorithm}")
    return _CONFIG_TYPES[algorithm](**parameters)
