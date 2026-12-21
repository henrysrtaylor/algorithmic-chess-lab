"""Reusable agent descriptions for individual games and tournaments."""

from dataclasses import dataclass

from chesslab.agents import (
    GreedyAgent,
    LLMAgent,
    MctsAgent,
    MinimaxAgent,
    Player,
    RandomAgent,
)
from chesslab.common.agentconfig import (
    AgentConfig,
    GreedyConfig,
    LLMConfig,
    MctsConfig,
    MinimaxConfig,
    RandomConfig,
)


@dataclass(frozen=True)
class AgentSetup:
    """A named config that creates a fresh agent whenever a game starts."""

    setup_id: str
    config: AgentConfig

    def __post_init__(self) -> None:
        if not isinstance(self.setup_id, str):
            raise TypeError("setup_id must be a str")
        if not self.setup_id.strip():
            raise ValueError("setup_id must not be empty")
        if not isinstance(
            self.config,
            (RandomConfig, GreedyConfig, MinimaxConfig, MctsConfig, LLMConfig),
        ):
            raise TypeError("Unsupported agent configuration")

    def create_agent(self) -> Player:
        config = self.config
        match config:
            case RandomConfig():
                return RandomAgent(config)
            case GreedyConfig():
                return GreedyAgent(config)
            case MinimaxConfig():
                return MinimaxAgent(config)
            case MctsConfig():
                return MctsAgent(config)
            case LLMConfig():
                return LLMAgent(config)
        raise TypeError("Unsupported agent configuration")
