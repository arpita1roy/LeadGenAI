from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime

from app.database import Base, engine
from app.models.lead import Lead
from app.models.approval import Approval
from app.routes.leads import router as leads_router
from app.routes.approvals import router as approvals_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="LeadGen AI",
    description="Agentic Lead Qualification and CRM",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5500"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(leads_router)
app.include_router(approvals_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to LeadGen AI",
        "status": "Backend is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }