
from typing import Optional, Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.lead import Lead
from app.models.approval import Approval


router = APIRouter(
    prefix="/api/approvals",
    tags=["Human Approval"]
)


class ApprovalRequest(BaseModel):
    lead_id: int
    proposed_status: str
    reason: Optional[str] = None


class ApprovalDecision(BaseModel):
    decision: Literal["approved", "rejected"]


@router.post("/")
def create_approval(
    request: ApprovalRequest,
    db: Session = Depends(get_db)
):
    lead = db.query(Lead).filter(
        Lead.id == request.lead_id
    ).first()

    if not lead:
        raise HTTPException(
            status_code=404,
            detail="Lead not found"
        )

    approval = Approval(
        lead_id=request.lead_id,
        action="update_status",
        proposed_status=request.proposed_status,
        reason=request.reason,
        status="Pending"
    )

    db.add(approval)
    db.commit()
    db.refresh(approval)

    return {
        "message": "Approval request created",
        "approval_id": approval.id,
        "lead_id": approval.lead_id,
        "proposed_status": approval.proposed_status,
        "status": approval.status
    }


@router.get("/pending")
def get_pending_approvals(
    db: Session = Depends(get_db)
):
    approvals = db.query(Approval).filter(
        Approval.status == "Pending"
    ).order_by(Approval.id.desc()).all()

    return [
        {
            "id": approval.id,
            "lead_id": approval.lead_id,
            "action": approval.action,
            "proposed_status": approval.proposed_status,
            "reason": approval.reason,
            "status": approval.status
        }
        for approval in approvals
    ]


@router.post("/{approval_id}/decision")
def decide_approval(
    approval_id: int,
    decision_data: ApprovalDecision,
    db: Session = Depends(get_db)
):
    approval = db.query(Approval).filter(
        Approval.id == approval_id
    ).first()

    if not approval:
        raise HTTPException(
            status_code=404,
            detail="Approval request not found"
        )

    if approval.status != "Pending":
        raise HTTPException(
            status_code=400,
            detail="This approval has already been decided"
        )

    if decision_data.decision == "approved":
        lead = db.query(Lead).filter(
            Lead.id == approval.lead_id
        ).first()

        if not lead:
            raise HTTPException(
                status_code=404,
                detail="Lead not found"
            )

        lead.status = approval.proposed_status
        approval.status = "Approved"

    else:
        approval.status = "Rejected"

    db.commit()
    db.refresh(approval)

    return {
        "approval_id": approval.id,
        "status": approval.status,
        "lead_id": approval.lead_id
    }
