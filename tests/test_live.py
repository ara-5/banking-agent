"""Both real services, using the sample scans. Run with: pytest -m live"""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from agent.config import settings
from agent.main import app

# BankDoc AI next to this folder, under the name the README uses or its repository name.
_NEXT_DOOR = [Path(__file__).parents[2] / name / "samples" for name in ("document-intake", "BankDoc-AI")]
SAMPLES = next((path for path in _NEXT_DOOR if path.exists()), _NEXT_DOOR[0])

pytestmark = [
    pytest.mark.live,
    pytest.mark.skipif(not SAMPLES.exists(), reason="BankDoc AI samples not found"),
]


@pytest.mark.parametrize(
    ("statement", "stops_at"),
    [("bank_statement.pdf", "decision"), ("bank_statement_tampered.png", "document_review")],
)
def test_sample_application(tmp_path, monkeypatch, statement, stops_at):
    monkeypatch.setattr(settings, "data_dir", tmp_path)
    files = [("files", (n, (SAMPLES / n).read_bytes())) for n in ("payslip.png", statement)]
    form = {"applicant_name": "Asha Verma", "amount": "300000", "term_months": "24"}
    with TestClient(app) as client:
        app_id = client.post("/applications", data=form, files=files).json()["id"]
        result = client.get(f"/applications/{app_id}").json()
    print(result)
    assert result["status"] == "waiting"
    assert result["waiting_for"]["kind"] == stops_at, result["waiting_for"]
