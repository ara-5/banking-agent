from fastapi.testclient import TestClient

from agent.main import app
from agent.services import ServiceUnavailable

APPROVE = {"officer": "Sam", "decision": "approve", "reason": "Stable income"}


def problems(application):
    assert application["status"] == "waiting"
    assert application["waiting_for"]["kind"] == "document_review"
    return " ".join(application["waiting_for"]["problems"])


def test_clean_application_waits_for_the_officer_then_finishes(apply, answer):
    application = apply()
    waiting = application["waiting_for"]
    assert (application["status"], waiting["kind"]) == ("waiting", "decision")
    assert waiting["assessment"]["monthly_payment"] == "14122.04"
    assert waiting["assessment"]["within_policy"] is True

    done = answer(application, "decision", **APPROVE)
    assert done["status"] == "done"
    assert done["outcome"] == {
        "decision": "approve",
        "decided_by": "Sam",
        "reason": "Stable income",
        "within_policy": True,
    }


def test_too_much_debt_is_outside_policy_but_a_person_still_decides(apply):
    application = apply(existing_monthly_debt="25000")  # 53.1% of gross pay
    assert application["waiting_for"]["kind"] == "decision"
    assert application["waiting_for"]["assessment"]["within_policy"] is False
    assert application["outcome"] is None


def test_flagged_document_stops_for_review(apply, documents):
    documents["statement"]["issues"] = [{"code": "totals_mismatch", "message": "Row 2 is off."}]
    assert "Row 2 is off." in problems(apply())


def test_someone_elses_documents_stop_for_review(apply):
    found = problems(apply(applicant_name="Ravi Nair"))
    assert "payslip is for AshaVerma" in found
    assert "account belongs to Asha Verma" in found


def test_salary_missing_from_the_statement_stops_for_review(apply, documents):
    documents["payslip"]["data"] |= {"gross_pay": "93700.00", "net_pay": "82434.50"}
    assert "does not confirm the salary" in problems(apply())


def test_correction_is_checked_again(apply, answer, documents):
    documents["payslip"]["data"]["net_pay"] = "62434.00"
    documents["payslip"]["issues"] = [{"code": "totals_mismatch", "message": "Net pay is off."}]
    application = apply()
    review = {"reviewer": "Kim", "action": "correct", "reason": "Misread digit"}

    still_wrong = answer(
        application, "document-review", **review, corrections={"payslip": {"net_pay": "1.00"}}
    )
    assert "is not net pay" in problems(still_wrong)

    fixed = answer(
        still_wrong, "document-review", **review, corrections={"payslip": {"net_pay": "62434.50"}}
    )
    assert fixed["waiting_for"]["kind"] == "decision"
    assert fixed["waiting_for"]["accepted_problems"] == []
    assert [r["reviewer"] for r in fixed["reviews"]] == ["Kim", "Kim"]


def test_accepted_problem_is_shown_to_the_officer(apply, answer):
    application = apply(applicant_name="Asha V. Verma")
    accepted = answer(
        application, "document-review", reviewer="Kim", action="accept", reason="Checked her ID"
    )
    assert accepted["waiting_for"]["kind"] == "decision"
    assert len(accepted["waiting_for"]["accepted_problems"]) == 2
    assert "A reviewer accepted this problem" in accepted["waiting_for"]["summary"][-1]


def test_review_can_decline(apply, answer):
    application = apply(files=["payslip"])
    done = answer(
        application, "document-review", reviewer="Kim", action="decline", reason="No statement"
    )
    assert (done["status"], done["outcome"]["decision"]) == ("done", "decline")


def test_missing_document_cannot_be_accepted(apply, answer):
    application = apply(files=["payslip"])
    assert "no readable bank statement" in problems(application)
    after = answer(
        application, "document-review", 409, reviewer="Kim", action="accept", reason="Fine"
    )
    assert after["status"] == "waiting"


def test_decision_cannot_skip_the_document_review(apply, answer):
    application = apply(files=["payslip"])
    assert answer(application, "decision", 409, **APPROVE)["outcome"] is None


def test_second_decision_is_refused(apply, answer):
    application = apply()
    answer(application, "decision", **APPROVE)
    after = answer(application, "decision", 409, **(APPROVE | {"decision": "decline"}))
    assert after["outcome"]["decision"] == "approve"


def test_retry_carries_on_after_an_outage(apply, answer, documents, monkeypatch):
    monkeypatch.setattr("langgraph.pregel._retry.time.sleep", lambda seconds: None)
    working = documents["statement"]
    documents["statement"] = ServiceUnavailable("down")
    application = apply()
    assert application["status"] == "failed"

    documents["statement"] = working
    assert answer(application, "retry")["waiting_for"]["kind"] == "decision"


def test_application_survives_a_restart(apply):
    application = apply()
    with TestClient(app) as restarted:  # a new graph and a new connection, same file
        url = f"/applications/{application['id']}"
        assert restarted.get(url).json() == application
        restarted.post(f"{url}/decision", json=APPROVE)
        assert restarted.get(url).json()["status"] == "done"


def test_bad_requests_are_refused(client):
    files = [("files", ("a", "payslip"))]
    form = {"applicant_name": "Asha", "amount": "-5", "term_months": "24"}
    assert client.post("/applications", data=form, files=files).status_code == 422
    form["amount"] = "5"
    assert client.post("/applications", data=form, files=files * 5).status_code == 422
    unknown = "00000000-0000-0000-0000-000000000000"
    assert client.get(f"/applications/{unknown}").status_code == 404


def test_zero_gross_pay_goes_to_review_and_cannot_be_accepted(apply, documents):
    # The UAE limits divide by gross pay, so zero must never reach the assessment.
    documents["payslip"]["data"]["gross_pay"] = "0.00"
    application = apply()
    assert "gross_pay" in problems(application)
    assert application["waiting_for"]["can_accept"] is False


def test_summary_names_the_rules_that_fail(apply):
    application = apply(term_months="60", months_to_retirement="36")
    summary = application["waiting_for"]["summary"]
    assert summary[-1] == "The application is outside policy: Term."
    assert any("AED 73,700.00 gross and 62,434.50 net" in line for line in summary)
