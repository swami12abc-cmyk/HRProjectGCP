from datetime import datetime, timezone
from typing import Literal
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(
    title="HR Agentic Workflow Lab",
    description="A safe training API for Git, GitHub Actions and GCP CI/CD.",
    version="1.0.0",
)

CASES: dict[str, dict] = {}

class CaseRequest(BaseModel):
    employee_name: str = Field(min_length=2, max_length=100)
    employee_email: str
    case_type: Literal["onboarding", "mobility"]
    country: str = Field(min_length=2, max_length=60)

class CaseResponse(BaseModel):
    case_id: str
    status: str
    assigned_agent: str
    created_at: str

@app.get("/")
def root():
    return {"application": "HR Agentic Workflow Lab", "status": "running"}

@app.get("/health")
def health():
    return {"status": "healthy", "timestamp": datetime.now(timezone.utc).isoformat()}

@app.post("/cases", response_model=CaseResponse, status_code=201)
def create_case(payload: CaseRequest):
    case_id = str(uuid4())
    agent = "onboarding-agent" if payload.case_type == "onboarding" else "mobility-agent"
    record = {
        "case_id": case_id,
        "employee_name": payload.employee_name,
        "employee_email": payload.employee_email,
        "case_type": payload.case_type,
        "country": payload.country,
        "status": "received",
        "assigned_agent": agent,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    CASES[case_id] = record
    return {key: record[key] for key in ("case_id", "status", "assigned_agent", "created_at")}

@app.get("/cases/{case_id}")
def get_case(case_id: str):
    if case_id not in CASES:
        raise HTTPException(status_code=404, detail="Case not found in this instance")
    return CASES[case_id]
