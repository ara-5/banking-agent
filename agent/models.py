"""The data that moves through the graph."""

import operator
from datetime import date
from decimal import Decimal
from typing import Annotated, Literal, TypedDict

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Application(BaseModel):
    applicant_name: str = Field(min_length=1, max_length=200)
    amount: Decimal = Field(gt=0, le=Decimal("1e9"), decimal_places=2)
    term_months: int = Field(ge=1, le=480)
    existing_monthly_debt: Decimal = Field(default=Decimal(0), ge=0, decimal_places=2)
    months_to_retirement: int | None = Field(default=None, ge=0, le=600)


# The parts of the BankDoc AI answer that this agent uses.
class Payslip(BaseModel):
    employer_name: str
    employee_name: str
    pay_date: date
    gross_pay: Decimal = Field(gt=0)
    total_deductions: Decimal
    net_pay: Decimal = Field(gt=0)


class Transaction(BaseModel):
    date: date
    description: str
    debit: Decimal | None = None
    credit: Decimal | None = None
    balance: Decimal


class BankStatement(BaseModel):
    bank_name: str
    account_holder: str
    account_number: str
    period_start: date
    period_end: date
    opening_balance: Decimal
    closing_balance: Decimal
    transactions: list[Transaction]


class PolicyCheck(BaseModel):
    rule: str
    passed: bool
    detail: str
    source: str


class Assessment(BaseModel):
    monthly_payment: Decimal
    debt_ratio: Decimal
    lowest_balance: Decimal
    within_policy: bool
    reasons: list[str]
    checks: list[PolicyCheck] = []  # absent in applications saved before the UAE policy


class Corrections(BaseModel):
    """Only the fields to change, e.g. {"payslip": {"net_pay": "62434.50"}}."""

    model_config = ConfigDict(extra="forbid")

    payslip: dict = {}
    bank_statement: dict = {}


class DocumentReview(BaseModel):
    reviewer: str = Field(min_length=1, max_length=200)
    action: Literal["correct", "accept", "decline"]
    reason: str = Field(min_length=1, max_length=2000)
    corrections: Corrections = Corrections()

    @model_validator(mode="after")
    def corrections_match_action(self) -> "DocumentReview":
        has_any = bool(self.corrections.payslip or self.corrections.bank_statement)
        if has_any != (self.action == "correct"):
            raise ValueError("send corrections with the action 'correct', and only then")
        return self


class OfficerDecision(BaseModel):
    officer: str = Field(min_length=1, max_length=200)
    decision: Literal["approve", "decline"]
    reason: str = Field(min_length=1, max_length=2000)


class State(TypedDict, total=False):
    """Saved after every step. Plain JSON values only, so old saves stay readable."""

    application: dict
    files: list[str]
    documents: Annotated[list[dict], operator.add]  # parallel readers append to this
    corrections: dict
    payslip: dict | None
    bank_statement: dict | None
    problems: list[str]
    reviews: Annotated[list[dict], operator.add]  # audit trail of every human review
    assessment: dict
    summary: list[str]
    outcome: dict
