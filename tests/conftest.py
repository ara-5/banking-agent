import copy
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from agent import services
from agent.config import settings
from agent.main import app

PAYSLIP = {
    "status": "accepted",
    "document_type": "payslip",
    "issues": [],
    "data": {
        "document_type": "payslip",
        "employer_name": "Northwind Textiles Ltd",
        "employee_name": "AshaVerma",  # OCR often loses the space
        "pay_date": "2026-11-30",
        "gross_pay": "73700.00",
        "total_deductions": "11265.50",
        "net_pay": "62434.50",
    },
}
STATEMENT = {
    "status": "accepted",
    "document_type": "bank_statement",
    "issues": [],
    "data": {
        "document_type": "bank_statement",
        "bank_name": "Harbour Community Bank",
        "account_holder": "Asha Verma",
        "account_number": "004417820936",
        "period_start": "2026-11-01",
        "period_end": "2026-11-30",
        "opening_balance": "42310.75",
        "closing_balance": "86745.25",
        "transactions": [
            {
                "date": "2026-11-02",
                "description": "Rent",
                "debit": "18000.00",
                "credit": None,
                "balance": "24310.75",
            },
            {
                "date": "2026-11-30",
                "description": "Salary",
                "debit": None,
                "credit": "62434.50",
                "balance": "86745.25",
            },
        ],
    },
}


@pytest.fixture
def documents(monkeypatch):
    """What BankDoc AI returns for each uploaded file. Tests may change these."""
    results = {"payslip": copy.deepcopy(PAYSLIP), "statement": copy.deepcopy(STATEMENT)}

    def read(path: Path):
        result = results[path.read_text()]
        if isinstance(result, Exception):
            raise result
        return result

    monkeypatch.setattr(services, "read_document", read)
    return results


@pytest.fixture
def client(tmp_path, monkeypatch, documents):
    monkeypatch.setattr(settings, "data_dir", tmp_path)
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def apply(client):
    """Start an application and return it once the graph stops."""

    def send(files=("payslip", "statement"), **changes):
        form = {"applicant_name": "Asha Verma", "amount": "300000", "term_months": "24"} | changes
        response = client.post(
            "/applications", data=form, files=[("files", (name, name)) for name in files]
        )
        assert response.status_code == 202, response.text
        return client.get(f"/applications/{response.json()['id']}").json()

    return send


@pytest.fixture
def answer(client):
    """Answer the question an application is waiting on, and return where it stops next."""

    def send(application, step, expect=202, **body):
        url = f"/applications/{application['id']}"
        response = client.post(f"{url}/{step}", json=body)
        assert response.status_code == expect, response.text
        return client.get(url).json()

    return send
