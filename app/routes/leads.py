
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.lead import Lead
from app.schemas.lead import LeadCreate, LeadResponse
from app.agent.qualifier import run_qualification

router = APIRouter(
    prefix="/api/leads",
    tags=["CRM Leads"]
)


@router.post("/", response_model=LeadResponse)
def create_lead(
    lead_data: LeadCreate,
    db: Session = Depends(get_db)
):
    # Check for duplicate email
    if lead_data.email:
        existing = db.query(Lead).filter(
            Lead.email == lead_data.email
        ).first()

        if existing:
            raise HTTPException(
                status_code=409,
                detail="Lead with this email already exists"
            )

    # Convert submitted lead information into text for the AI
    lead_info = lead_data.model_dump(exclude_none=True)

    conversation = "\n".join(
        f"{key}: {value}"
        for key, value in lead_info.items()
    )

    # Create the lead first, so it is not lost if AI qualification fails
    new_lead = Lead(**lead_data.model_dump())

    db.add(new_lead)
    db.commit()
    db.refresh(new_lead)

    # Run AI qualification and save the result
    try:
        qualification = run_qualification(conversation)

        # Update extracted lead information when available
        for field in [
            "name",
            "email",
            "company",
            "requirements",
            "budget",
            "timeline"
        ]:
            value = qualification.get(field)

            if value:
                setattr(new_lead, field, value)

        new_lead.score = qualification.get("score", 0)
        new_lead.category = qualification.get("category", "Cold")

        db.commit()
        db.refresh(new_lead)

    except Exception as error:
        # Keep the lead saved even if AI qualification is unavailable
        print(f"AI qualification failed: {error}")

    return new_lead


@router.get("/", response_model=list[LeadResponse])
def get_all_leads(db: Session = Depends(get_db)):
    return db.query(Lead).order_by(Lead.id.desc()).all()


@router.get("/{lead_id}", response_model=LeadResponse)
def get_lead(
    lead_id: int,
    db: Session = Depends(get_db)
):
    lead = db.query(Lead).filter(
        Lead.id == lead_id
    ).first()

    if not lead:
        raise HTTPException(
            status_code=404,
            detail="Lead not found"
        )

    return lead


@router.put("/{lead_id}", response_model=LeadResponse)
def update_lead(
    lead_id: int,
    lead_data: LeadCreate,
    db: Session = Depends(get_db)
):
    lead = db.query(Lead).filter(
        Lead.id == lead_id
    ).first()

    if not lead:
        raise HTTPException(
            status_code=404,
            detail="Lead not found"
        )

    update_data = lead_data.model_dump(exclude_unset=True)

    if update_data.get("email"):
        existing = db.query(Lead).filter(
            Lead.email == update_data["email"],
            Lead.id != lead_id
        ).first()

        if existing:
            raise HTTPException(
                status_code=409,
                detail="Email belongs to another lead"
            )

    for key, value in update_data.items():
        setattr(lead, key, value)

    db.commit()
    db.refresh(lead)

    return lead
@router.post("/{lead_id}/requalify", response_model=LeadResponse)
def requalify_lead(
    lead_id: int,
    db: Session = Depends(get_db)
):
    lead = db.query(Lead).filter(
        Lead.id == lead_id
    ).first()

    if not lead:
        raise HTTPException(
            status_code=404,
            detail="Lead not found"
        )

    # Prepare existing lead details for the AI
    conversation = "\n".join([
        f"name: {lead.name or ''}",
        f"email: {lead.email or ''}",
        f"company: {lead.company or ''}",
        f"requirements: {lead.requirements or ''}",
        f"budget: {lead.budget or ''}",
        f"timeline: {lead.timeline or ''}"
    ])

    try:
        qualification = run_qualification(conversation)

        for field in [
            "name",
            "email",
            "company",
            "requirements",
            "budget",
            "timeline"
        ]:
            value = qualification.get(field)

            if value:
                setattr(lead, field, value)

        lead.score = qualification.get("score", 0)
        lead.category = qualification.get("category", "Cold")

        db.commit()
        db.refresh(lead)

        return lead

    except Exception as error:
        db.rollback()
        raise HTTPException(
            status_code=502,
            detail=f"AI qualification failed: {str(error)}"
        )

