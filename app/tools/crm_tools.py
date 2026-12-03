
from langchain_core.tools import tool
from app.database import SessionLocal
from app.models.lead import Lead


@tool
def get_lead_details(lead_id: int) -> dict:
    """Retrieve the details of a CRM lead using its lead ID."""

    db = SessionLocal()

    try:
        lead = db.query(Lead).filter(
            Lead.id == lead_id
        ).first()

        if not lead:
            return {
                "success": False,
                "message": "Lead not found"
            }

        return {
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

    finally:
        db.close()


@tool
def get_hot_leads() -> list:
    """Retrieve all CRM leads categorized as Hot."""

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


crm_tools = [
    get_lead_details,
    get_hot_leads
]
