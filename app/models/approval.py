
from datetime import datetime

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from app.database import Base


class Approval(Base):
    __tablename__ = "approvals"

    id = Column(Integer, primary_key=True, index=True)

    lead_id = Column(
        Integer,
        ForeignKey("leads.id"),
        nullable=False
    )

    action = Column(String(50), nullable=False)
    proposed_status = Column(String(30), nullable=False)
    reason = Column(Text, nullable=True)

    status = Column(String(20), default="Pending")

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )
