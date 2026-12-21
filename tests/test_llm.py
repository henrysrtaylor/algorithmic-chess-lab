from unittest.mock import MagicMock, patch

import chess
import pytest

from chesslab.agents.llm_agent import LLMAgent


def test_llm_returns_move_from_response(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # set env suplies temp settings
    monkeypatch.setenv(
        "LLM_ENDPOINT",
        "https://example.services.ai.azure.com/openai/v1/",
    )
    monkeypatch.setenv("LLM_MODEL", "test-model")

    choice = MagicMock()
    choice.message.content = '{"move": "d2d4"}'

    # patch replaces OpenAI inside llm_agent
    with patch("chesslab.agents.llm_agent.OpenAI") as mock_openai:
        # return_value sets the return when the function is called
        client = mock_openai.return_value
        client.chat.completions.create.return_value.choices = [choice]

        agent = LLMAgent()
        move = agent.choose_move(chess.Board())

        assert move == chess.Move.from_uci("d2d4")
        client.chat.completions.create.assert_called_once()


def test_llm_rejects_illegal_move(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # set env suplies temp settings
    monkeypatch.setenv(
        "LLM_ENDPOINT",
        "https://example.services.ai.azure.com/openai/v1/",
    )
    monkeypatch.setenv("LLM_MODEL", "test-model")

    # this is an ilegal move
    choice = MagicMock()
    choice.message.content = '{"move": "e2e5"}'

    with patch("chesslab.agents.llm_agent.OpenAI") as mock_openai:
        client = mock_openai.return_value
        client.chat.completions.create.return_value.choices = [choice]

        agent = LLMAgent()

        with pytest.raises(ValueError, match="illegal move"):
            agent.choose_move(chess.Board())

        client.chat.completions.create.assert_called_once()


def test_llm_propagates_service_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # set env suplies temp settings
    monkeypatch.setenv(
        "LLM_ENDPOINT",
        "https://example.services.ai.azure.com/openai/v1/",
    )
    monkeypatch.setenv("LLM_MODEL", "test-model")

    with patch("chesslab.agents.llm_agent.OpenAI") as mock_openai:
        client = mock_openai.return_value
        # side_effect makes the mocked call raise instead of returning a response.
        client.chat.completions.create.side_effect = RuntimeError("Service unavailable")

        agent = LLMAgent()

        with pytest.raises(RuntimeError, match="Service unavailable"):
            agent.choose_move(chess.Board())

        client.chat.completions.create.assert_called_once()
