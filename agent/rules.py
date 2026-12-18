"""Every check and calculation. No language model is involved here."""

import re
from datetime import timedelta
from decimal import ROUND_HALF_UP, Decimal

from agent.config import settings
from agent.models import Application, Assessment, BankStatement, Payslip

_CENT = Decimal("0.01")


def monthly_payment(amount: Decimal, months: int, annual_rate: Decimal) -> Decimal:
    rate = annual_rate / 12
    if rate == 0:
        payment = amount / months
    else:
        payment = amount * rate / (1 - (1 + rate) ** -months)
    return payment.quantize(_CENT, ROUND_HALF_UP)


def same_name(a: str, b: str) -> bool:
    """OCR can lose spaces, so only letters and digits count."""
    return _squash(a) == _squash(b)


def _squash(name: str) -> str:
    return re.sub(r"[\W_]", "", name).casefold()


def find_problems(application: Application, slip: Payslip, statement: BankStatement) -> list[str]:
    """Things a person must settle before the numbers can be trusted."""
    problems = []
    if not same_name(application.applicant_name, slip.employee_name):
        problems.append(
            f"The payslip is for {slip.employee_name}, not {application.applicant_name}."
        )
    if not same_name(application.applicant_name, statement.account_holder):
        problems.append(
            f"The bank account belongs to {statement.account_holder}, "
            f"not {application.applicant_name}."
        )

    # Repeated here because a reviewer's corrections do not go through BankDoc AI.
    if slip.gross_pay - slip.total_deductions != slip.net_pay:
        problems.append("On the payslip, gross pay minus deductions is not net pay.")
    moved = sum((t.credit or 0) - (t.debit or 0) for t in statement.transactions)
    if statement.opening_balance + moved != statement.closing_balance:
        problems.append("The transactions do not lead to the closing balance.")

    window = timedelta(days=settings.salary_window_days)
    if not any(
        t.credit == slip.net_pay and abs(t.date - slip.pay_date) <= window
        for t in statement.transactions
    ):
        problems.append(
            f"No deposit of {slip.net_pay} within {window.days} days of {slip.pay_date}, "
            "so the bank statement does not confirm the salary."
        )
    return problems


def assess(application: Application, slip: Payslip, statement: BankStatement) -> Assessment:
    payment = monthly_payment(application.amount, application.term_months, settings.annual_rate)
    ratio = (payment + application.existing_monthly_debt) / slip.net_pay
    balances = [statement.opening_balance, *(t.balance for t in statement.transactions)]
    lowest = min(balances)

    limit = settings.max_debt_ratio
    reasons = [
        f"Debt payments would take {ratio:.1%} of net pay; the limit is {limit:.1%}.",
        f"The lowest balance in the statement period was {lowest}.",
    ]
    return Assessment(
        monthly_payment=payment,
        debt_ratio=ratio.quantize(Decimal("0.0001")),
        lowest_balance=lowest,
        within_policy=ratio <= limit and lowest >= 0,
        reasons=reasons,
    )
