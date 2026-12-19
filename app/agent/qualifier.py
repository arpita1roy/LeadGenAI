import os
from pathlib import Path
from typing import TypedDict, Optional

from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, START, END

from app.agent.execution_controller import (
    create_llm,
    execute_agent,
    MAX_GRAPH_STEPS
)


# Load API key from project root .env
PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


# Structured information extracted by the AI
class LeadInformation(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    company: Optional[str] = None

    requirements: Optional[str] = None
    budget: Optional[str] = None
    timeline: Optional[str] = None

    missing_information: list[str] = Field(default_factory=list)
    next_question: Optional[str] = None


# LangGraph state
class QualificationState(TypedDict):
    conversation: str
    qualification: dict


def qualify_lead(state: QualificationState):
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError(
            "GROQ_API_KEY not found. Check your project .env file."
        )

    llm = create_llm(api_key)
    structured_llm = llm.with_structured_output(LeadInformation)

    prompt = f"""
You are a professional AI lead qualification assistant.

Analyze the prospect conversation and extract only information
explicitly provided by the prospect.

Do not invent names, emails, companies, budgets or timelines.
Use null when information is unavailable.

Identify which important information is missing.
Ask one relevant next question to continue qualification.

Conversation:
{state["conversation"]}
"""

    result = structured_llm.invoke(prompt)

    # Calculate score using transparent rules
    score = 0

    if result.requirements:
        score += 30

    if result.budget:
        score += 25

    if result.timeline:
        score += 25

    if result.company:
        score += 10

    if result.email:
        score += 10

    if score >= 70:
        category = "Hot"
    elif score >= 40:
        category = "Warm"
    else:
        category = "Cold"

    qualification = result.model_dump()

    qualification["score"] = score
    qualification["category"] = category

    return {"qualification": qualification}


# Build LangGraph workflow
workflow = StateGraph(QualificationState)

workflow.add_node("qualify_lead", qualify_lead)

workflow.add_edge(START, "qualify_lead")
workflow.add_edge("qualify_lead", END)

lead_qualification_graph = workflow.compile()

def run_qualification(conversation: str):

    def execute():
        result = lead_qualification_graph.invoke(
            {
                "conversation": conversation,
                "qualification": {}
            },
            config={
                "recursion_limit": MAX_GRAPH_STEPS
            }
        )

        return result["qualification"]

    return execute_agent(execute)