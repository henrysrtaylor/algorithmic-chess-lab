"""Agents that can play in the chess environment."""

from chesslab.agents.base import Player
from chesslab.agents.greedy_agent import GreedyAgent
from chesslab.agents.random_agent import RandomAgent

__all__ = ["GreedyAgent", "Player", "RandomAgent"]
