import pytest

from app.agent.execution_controller import execute_agent
from app.agent import qualifier


def test_execute_agent_propagates_failure():

    def failing_agent():
        raise RuntimeError("Simulated agent failure")

    with pytest.raises(
        RuntimeError,
        match="Simulated agent failure"
    ):
        execute_agent(failing_agent)


def test_qualification_propagates_llm_failure(monkeypatch):

    class FakeStructuredLLM:

        def invoke(self, prompt):
            raise RuntimeError("Simulated Groq failure")

    class FakeLLM:

        def with_structured_output(self, schema):
            return FakeStructuredLLM()

    monkeypatch.setattr(
        qualifier,
        "create_llm",
        lambda api_key: FakeLLM()
    )

    with pytest.raises(
        RuntimeError,
        match="Simulated Groq failure"
    ):
        qualifier.run_qualification(
            "We need an AI chatbot for customer support."
        )