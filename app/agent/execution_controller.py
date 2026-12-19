
import logging
import time
import uuid
from datetime import datetime, timezone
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
    """Create a Groq model with controlled timeout and retries."""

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
    """Execute an agent function with centralized tracing and logging."""

    execution_id = str(uuid.uuid4())
    agent_name = getattr(
        agent_function,
        "__name__",
        "unknown_agent"
    )

    start_time = time.perf_counter()
    started_at = datetime.now(timezone.utc).isoformat()

    logger.info(
        "Agent execution started | execution_id=%s | agent=%s | started_at=%s",
        execution_id,
        agent_name,
        started_at
    )

    try:
        result = agent_function(*args, **kwargs)

        duration_ms = round(
            (time.perf_counter() - start_time) * 1000,
            2
        )

        logger.info(
            "Agent execution completed | execution_id=%s | agent=%s | "
            "status=success | duration_ms=%s",
            execution_id,
            agent_name,
            duration_ms
        )

        return result

    except Exception:
        duration_ms = round(
            (time.perf_counter() - start_time) * 1000,
            2
        )

        logger.exception(
            "Agent execution failed | execution_id=%s | agent=%s | "
            "status=failed | duration_ms=%s",
            execution_id,
            agent_name,
            duration_ms
        )

        raise
