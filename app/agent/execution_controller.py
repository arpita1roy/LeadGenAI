
import logging
from typing import Any, Callable
from langchain_groq import ChatGroq



# Configure harness logging
logger = logging.getLogger("leadgen.agent")

if not logger.handlers:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )


# Centralized execution policies
API_TIMEOUT_SECONDS = 60
API_MAX_RETRIES = 2
MAX_GRAPH_STEPS = 5


def create_llm(api_key: str) -> ChatGroq:
    """
    Create a Groq model with controlled timeout and retries.
    """

    return ChatGroq(
        model="openai/gpt-oss-20b",
        temperature=0,
        api_key=api_key,
        timeout=API_TIMEOUT_SECONDS,
        max_retries=API_MAX_RETRIES
    )


def execute_agent(
    agent_function: Callable[..., Any],
    *args: Any,
    **kwargs: Any
) -> Any:
    """
    Execute an agent function with centralized logging
    and safe failure reporting.
    """

    logger.info("Agent execution started")

    try:
        result = agent_function(*args, **kwargs)

        logger.info("Agent execution completed successfully")

        return result

    except Exception:
        logger.exception("Agent execution failed")
        raise
