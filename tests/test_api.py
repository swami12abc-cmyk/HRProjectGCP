from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_create_onboarding_case():
    response = client.post("/cases", json={
        "employee_name": "Asha Patel",
        "employee_email": "asha@example.com",
        "case_type": "onboarding",
        "country": "India",
    })
    assert response.status_code == 201
    assert response.json()["assigned_agent"] == "onboarding-agent"

def test_invalid_case_type():
    response = client.post("/cases", json={
        "employee_name": "Asha Patel",
        "employee_email": "asha@example.com",
        "case_type": "payroll",
        "country": "India",
    })
    assert response.status_code == 422
