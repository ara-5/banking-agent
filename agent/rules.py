"""Every check and calculation. No language model is involved here."""

import re
from datetime import timedelta
from decimal import ROUND_HALF_UP, Decimal

from agent.config import settings
from agent.models import Application, Assessment, BankStatement, Payslip, PolicyCheck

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


_CBUAE = "UAE Central Bank, personal loans"


def assess(application: Application, slip: Payslip, statement: BankStatement) -> Assessment:
    """Apply each rule of the UAE policy (POLICY.md) and say which passed and why."""
    payment = monthly_payment(application.amount, application.term_months, settings.annual_rate)
    basis = settings.debt_ratio_income
    income = slip.gross_pay if basis == "gross" else slip.net_pay
    ratio = (payment + application.existing_monthly_debt) / income
    balances = [statement.opening_balance, *(t.balance for t in statement.transactions)]
    lowest = min(balances)

    retires = application.months_to_retirement
    past_retirement = retires is not None and retires < application.term_months
    limit = settings.retirement_debt_ratio if past_retirement else settings.max_debt_ratio
    multiple = application.amount / slip.gross_pay
    max_amount = settings.max_salary_multiple * slip.gross_pay
    debts = "this loan" + (" and existing debts" if application.existing_monthly_debt else "")

    checks = [
        PolicyCheck(
            rule="Debt burden",
            passed=ratio <= limit,
            detail=(
                f"Payments on {debts} would take {ratio:.1%} of {basis} monthly pay; "
                f"the limit is {(limit * 100).normalize():f}%"
                + (" because the loan runs past retirement." if past_retirement else ".")
            ),
            source=(
                f"{_CBUAE}: after retirement, deductions of at most 30% of income or pension"
                if past_retirement
                else f"{_CBUAE}: monthly deductions of at most half of salary and regular income"
            ),
        ),
        PolicyCheck(
            rule="Loan size",
            passed=application.amount <= max_amount,
            detail=(
                f"The loan of {application.amount:,.2f} is {multiple:.1f} times gross monthly pay; "
                f"the most is {settings.max_salary_multiple.normalize():f} times, {max_amount:,.2f}."
            ),
            source=f"{_CBUAE}: at most 20 times salary or total income",
        ),
        PolicyCheck(
            rule="Term",
            passed=application.term_months <= settings.max_term_months,
            detail=(
                f"The term is {application.term_months} months; "
                f"the most is {settings.max_term_months}."
            ),
            source=f"{_CBUAE}: repayment period of at most 48 months",
        ),
        PolicyCheck(
            rule="Account balance",
            passed=lowest >= 0,
            detail=f"The lowest balance in the statement period was {lowest:,.2f}.",
            source="Lender's own check, not a Central Bank rule",
        ),
    ]
    return Assessment(
        monthly_payment=payment,
        debt_ratio=ratio.quantize(Decimal("0.0001")),
        lowest_balance=lowest,
        within_policy=all(check.passed for check in checks),
        reasons=[check.detail for check in checks],
        checks=checks,
    )
