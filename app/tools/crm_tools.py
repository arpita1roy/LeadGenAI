
import logging
import time

from langchain_core.tools import tool

from app.database import SessionLocal
from app.models.lead import Lead
from app.agent.tool_permissions import (
    PermissionLevel,
    check_tool_permission
)


logger = logging.getLogger("leadgen.tools")


@tool
def get_lead_details(lead_id: int) -> dict:
    """Retrieve the details of a CRM lead using its lead ID."""

    tool_name = "get_lead_details"
    start_time = time.perf_counter()

    logger.info(
        "Tool execution started | tool=%s | lead_id=%s",
        tool_name,
        lead_id
    )

    try:
        if not check_tool_permission(
            tool_name,
            PermissionLevel.READ
        ):
            raise PermissionError(
                "Access denied: Lead details read permission required."
            )

        db = SessionLocal()

        try:
            lead = db.query(Lead).filter(
                Lead.id == lead_id
            ).first()

            if not lead:
                result = {
                    "success": False,
                    "message": "Lead not found"
                }
            else:
                result = {
                    "success": True,
                    "lead": {
                        "id": lead.id,
                        "name": lead.name,
                        "email": lead.email,
                        "company": lead.company,
                        "requirements": lead.requirements,
                        "budget": lead.budget,
                        "timeline": lead.timeline,
                        "score": lead.score,
                        "category": lead.category,
                        "status": lead.status
                    }
                }

            return result

        finally:
            db.close()

    except Exception:
        logger.exception(
            "Tool execution failed | tool=%s | lead_id=%s",
            tool_name,
            lead_id
        )
        raise

    finally:
        duration_ms = round(
            (time.perf_counter() - start_time) * 1000,
            2
        )

        logger.info(
            "Tool execution finished | tool=%s | duration_ms=%s",
            tool_name,
            duration_ms
        )


@tool
def get_hot_leads() -> list:
    """Retrieve all CRM leads categorized as Hot."""

    tool_name = "get_hot_leads"
    start_time = time.perf_counter()

    logger.info(
        "Tool execution started | tool=%s",
        tool_name
    )

    try:
        if not check_tool_permission(
            tool_name,
            PermissionLevel.READ
        ):
            raise PermissionError(
                "Access denied: Hot leads read permission required."
            )

        db = SessionLocal()

        try:
            leads = db.query(Lead).filter(
                Lead.category == "Hot"
            ).order_by(Lead.score.desc()).all()

            return [
                {
                    "id": lead.id,
                    "name": lead.name,
                    "company": lead.company,
                    "email": lead.email,
                    "score": lead.score,
                    "category": lead.category,
                    "status": lead.status
                }
                for lead in leads
            ]

        finally:
            db.close()

    except Exception:
        logger.exception(
            "Tool execution failed | tool=%s",
            tool_name
        )
        raise

    finally:
        duration_ms = round(
            (time.perf_counter() - start_time) * 1000,
            2
        )

        logger.info(
            "Tool execution finished | tool=%s | duration_ms=%s",
            tool_name,
            duration_ms
        )


crm_tools = [
    get_lead_details,
    get_hot_leads
]
