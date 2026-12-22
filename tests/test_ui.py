from pathlib import Path

from agent.config import settings

STATIC = Path(__file__).parents[1] / "agent" / "static"


def test_home_page_is_served(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert "<title>" in response.text


def test_page_writes_text_never_html():
    # Names and descriptions come from scanned documents: treat them as text, always.
    page = (STATIC / "index.html").read_text(encoding="utf-8")
    for unsafe in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "eval("):
        assert unsafe not in page


def test_view_includes_the_application_and_its_checks(apply):
    application = apply()
    assert application["application"]["applicant_name"] == "Asha Verma"
    assert [c["rule"] for c in application["assessment"]["checks"]] == [
        "Debt burden", "Loan size", "Term", "Account balance",
    ]
    assert application["progress"] is None  # only while processing


def test_sample_application_runs_on_the_bundled_documents(client, monkeypatch, tmp_path):
    # The fake BankDoc AI in conftest answers by file content.
    for name, content in [("payslip.png", "payslip"), ("bank_statement.pdf", "statement")]:
        (tmp_path / name).write_text(content)
    monkeypatch.setattr(settings, "samples_dir", tmp_path)
    started = client.post("/demo/applications", params={"statement": "clean"})
    assert started.status_code == 202, started.text
    application = client.get(f"/applications/{started.json()['id']}").json()
    assert application["waiting_for"]["kind"] == "decision"
    assert client.post("/demo/applications", params={"statement": "other"}).status_code == 422


def test_bundled_samples_exist():
    for name in ("payslip.png", "bank_statement.pdf", "bank_statement_tampered.png"):
        assert (settings.samples_dir / name).stat().st_size > 1000
