from pydantic import BaseModel, ConfigDict
from typing import Optional


class LeadCreate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    company: Optional[str] = None
    requirements: Optional[str] = None
    budget: Optional[str] = None
    timeline: Optional[str] = None


class LeadResponse(BaseModel):
    id: int
    name: Optional[str] = None
    email: Optional[str] = None
    company: Optional[str] = None
    requirements: Optional[str] = None
    budget: Optional[str] = None
    timeline: Optional[str] = None
    score: float
    category: str
    status: str

    # AI qualification processing status
    qualification_status: str

    model_config = ConfigDict(from_attributes=True)