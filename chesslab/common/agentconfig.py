"""Validated configuration for chess agents."""

import os
from collections.abc import Callable
from dataclasses import dataclass, field
from math import isfinite
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv


@dataclass
class MinimaxConfig:
    """Settings for minimax search."""

    depth: int = 5
    pruning: bool = True
    move_ordering: bool = True
    seed: int | None = 37

    def __post_init__(self) -> None:
        if type(self.depth) is not int:
            raise TypeError("depth must be an int")
        if self.depth <= 0:
            raise ValueError("depth must be positive")
        if not isinstance(self.pruning, bool):
            raise TypeError("pruning must be a bool")
        if not isinstance(self.move_ordering, bool):
            raise TypeError("move_ordering must be a bool")
        if self.seed is not None and type(self.seed) is not int:
            raise TypeError("seed must be an int or None")


@dataclass
class MctsConfig:
    """Settings for time-bounded MCTS search."""

    time_s: int = 5
    max_rollout: int = 20
    exploration_parameter: float = 0.75
    seed: int | None = 37
    decisive_moves: bool = True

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
        if not isinstance(self.decisive_moves, bool):
            raise TypeError("decisive_moves must be a bool")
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


@dataclass
class LLMConfig:
    """LLM connection settings loaded from the environment."""

    reasoning_effort: Literal["none", "low", "medium", "high", "xhigh"] = "low"
    max_completion_tokens: int = 5000
    endpoint: str = field(init=False)
    model: str = field(init=False)

    def __post_init__(self) -> None:
        if self.reasoning_effort not in ("none", "low", "medium", "high", "xhigh"):
            raise ValueError(
                "reasoning_effort must be none, low, medium, high, or xhigh"
            )
        if type(self.max_completion_tokens) is not int:
            raise TypeError("max_completion_tokens must be an int")
        if self.max_completion_tokens <= 0:
            raise ValueError("max_completion_tokens must be positive")

        load_dotenv(Path(__file__).resolve().parents[2] / ".env")
        self.endpoint = os.getenv("LLM_ENDPOINT", "").strip()
        self.model = os.getenv("LLM_MODEL", "").strip()
        if not self.endpoint or not self.model:
            raise ValueError("Set LLM_ENDPOINT and LLM_MODEL")


type AgentConfig = RandomConfig | GreedyConfig | MinimaxConfig | MctsConfig | LLMConfig

_CONFIG_TYPES: dict[str, Callable[..., AgentConfig]] = {
    "random": RandomConfig,
    "greedy": GreedyConfig,
    "minimax": MinimaxConfig,
    "mcts": MctsConfig,
    "llm": LLMConfig,
}


def make_config(algorithm: str, **parameters: str | int | float | None) -> AgentConfig:
    """Construct a validated config from an algorithm name and keyword settings."""
    if algorithm not in _CONFIG_TYPES:
        raise ValueError(f"Unknown algorithm: {algorithm}")
    return _CONFIG_TYPES[algorithm](**parameters)
