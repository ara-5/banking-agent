from decimal import Decimal

import httpx
import pytest

from agent import services
from agent.rules import monthly_payment


@pytest.mark.parametrize(
    ("amount", "months", "rate", "expected"),
    [
        ("1200", 12, "0", "100.00"),
        ("10000", 12, "0.12", "888.49"),
        ("200000", 360, "0.06", "1199.10"),
    ],
)
def test_monthly_payment(amount, months, rate, expected):
    assert monthly_payment(Decimal(amount), months, Decimal(rate)) == Decimal(expected)


def test_intake_refusal_and_outage_are_different(monkeypatch, tmp_path):
    path = tmp_path / "document-1"
    path.write_bytes(b"x")
    request = httpx.Request("POST", "http://test")

    def respond(code):
        response = httpx.Response(code, json={"detail": "Nope."}, request=request)
        monkeypatch.setattr(services.httpx, "post", lambda *a, **k: response)

    respond(415)
    assert services.read_document(path)["status"] == "unsupported"
    respond(503)
    with pytest.raises(services.ServiceUnavailable):
        services.read_document(path)


# UAE policy: see POLICY.md. Gross pay 73,700; 300,000 over 24 months costs 14,122.04 a month.
from agent.config import settings  # noqa: E402
from agent.models import Application, BankStatement, Payslip  # noqa: E402
from agent.rules import assess  # noqa: E402
from tests.conftest import PAYSLIP, STATEMENT  # noqa: E402

SLIP = Payslip.model_validate(PAYSLIP["data"])
BANK = BankStatement.model_validate(STATEMENT["data"])


def run(**changes):
    form = {"applicant_name": "Asha Verma", "amount": "300000", "term_months": 24} | changes
    result = assess(Application(**form), SLIP, BANK)
    return result, {check.rule: check for check in result.checks}


def test_every_rule_is_reported_with_its_source():
    result, checks = run()
    assert result.within_policy
    assert list(checks) == ["Debt burden", "Loan size", "Term", "Account balance"]
    assert all(check.passed and check.source for check in checks.values())
    assert result.debt_ratio == Decimal("0.1916")  # of gross pay, not net


def test_debt_burden_counts_existing_debt_and_allows_exactly_half():
    _, checks = run(existing_monthly_debt="22727.96")  # 36,850.00 of 73,700.00
    assert checks["Debt burden"].passed
    result, checks = run(existing_monthly_debt="22727.97")
    assert not checks["Debt burden"].passed and not result.within_policy


def test_loan_size_is_at_most_twenty_times_gross_salary():
    _, checks = run(amount="1474000.00", term_months=48)
    assert checks["Loan size"].passed
    _, checks = run(amount="1474000.01", term_months=48)
    assert not checks["Loan size"].passed


def test_term_is_at_most_48_months():
    assert run(term_months=48)[1]["Term"].passed
    result, checks = run(term_months=49)
    assert not checks["Term"].passed and not result.within_policy


def test_a_loan_that_runs_into_retirement_has_a_30_percent_limit():
    # 24,122.04 is 32.7% of gross pay: inside 50%, outside 30%.
    _, checks = run(existing_monthly_debt="10000", months_to_retirement=24)
    assert checks["Debt burden"].passed  # repaid before retirement
    _, checks = run(existing_monthly_debt="10000", months_to_retirement=23)
    assert not checks["Debt burden"].passed
    assert "30%" in checks["Debt burden"].detail


def test_negative_balance_is_outside_policy():
    overdrawn = BANK.model_copy(update={"opening_balance": Decimal("-1.00")})
    result = assess(Application(applicant_name="A", amount="300000", term_months=24), SLIP, overdrawn)
    checks = {check.rule: check for check in result.checks}
    assert not checks["Account balance"].passed and not result.within_policy


def test_net_pay_basis_can_be_chosen(monkeypatch):
    monkeypatch.setattr(settings, "debt_ratio_income", "net")
    result, _ = run()
    assert result.debt_ratio == Decimal("0.2262")
