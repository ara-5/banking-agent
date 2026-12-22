"""The agent: which step runs when, and where it stops for a person."""

from decimal import Decimal
from pathlib import Path
from typing import Literal

from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph
from langgraph.types import Command, RetryPolicy, Send, interrupt
from pydantic import ValidationError

from agent import rules, services
from agent.models import (
    Application,
    BankStatement,
    DocumentReview,
    OfficerDecision,
    Payslip,
    State,
)

_MODELS = {"payslip": Payslip, "bank_statement": BankStatement}


def start_reading(state: State) -> list[Send]:
    return [Send("read_document", {"file": file}) for file in state["files"]]


def read_document(task: dict) -> State:
    return {"documents": [services.read_document(Path(task["file"]))]}


def check_documents(
    state: State,
) -> Command[Literal["review_documents", "assess_application"]]:
    problems: list[str] = []
    found: dict = {}

    for number, document in enumerate(state["documents"], start=1):
        if document["document_type"] not in _MODELS:
            details = " ".join(issue["message"] for issue in document["issues"])
            problems.append(
                f"File {number} is not a payslip or a bank statement. {details}".strip()
            )

    corrections = state.get("corrections", {})
    for kind, model in _MODELS.items():
        label = kind.replace("_", " ")
        matches = [d for d in state["documents"] if d["document_type"] == kind]
        changes = corrections.get(kind, {})
        if len(matches) > 1:
            problems.append(f"There is more than one {label}. Only the first one is used.")
        if matches and not changes:
            problems += [f"{label.capitalize()}: {i['message']}" for i in matches[0]["issues"]]

        values = ((matches[0]["data"] if matches else None) or {}) | changes
        found[kind] = None
        if not values:
            problems.append(f"There is no readable {label}.")
            continue
        try:
            found[kind] = model.model_validate(values).model_dump(mode="json")
        except ValidationError as exc:
            fields = ", ".join(".".join(map(str, e["loc"])) for e in exc.errors())
            problems.append(f"The {label} has missing or invalid values: {fields}.")

    if all(found.values()):
        problems += rules.find_problems(*_load(state | found))
    return Command(
        update={**found, "problems": problems},
        goto="review_documents" if problems else "assess_application",
    )


def review_documents(
    state: State,
) -> Command[Literal["check_documents", "assess_application", "__end__"]]:
    complete = bool(state["payslip"] and state["bank_statement"])
    answer = interrupt(
        {
            "kind": "document_review",
            "problems": state["problems"],
            "can_accept": complete,
            "payslip": state["payslip"],
            "bank_statement": state["bank_statement"],
        }
    )
    review = DocumentReview.model_validate(answer)
    update: State = {"reviews": [review.model_dump(mode="json") | {"problems": state["problems"]}]}

    if review.action == "decline":
        update["outcome"] = {
            "decision": "decline",
            "decided_by": review.reviewer,
            "reason": review.reason,
        }
        return Command(update=update, goto=END)
    if review.action == "accept" and complete:
        return Command(update=update, goto="assess_application")

    earlier = state.get("corrections", {})
    new = review.corrections.model_dump()
    update["corrections"] = {kind: earlier.get(kind, {}) | new[kind] for kind in _MODELS}
    return Command(update=update, goto="check_documents")


def assess_application(state: State) -> State:
    return {"assessment": rules.assess(*_load(state)).model_dump(mode="json")}


def summarise(state: State) -> State:
    """Built from the facts by code. A small model got the meaning wrong when it wrote this."""
    application, slip, _ = _load(state)
    assessment = state["assessment"]
    summary = [
        f"{application.applicant_name} asks for AED {application.amount:,.2f} "
        f"over {application.term_months} months.",
        f"The monthly payment would be AED {Decimal(assessment['monthly_payment']):,.2f}. "
        f"Monthly pay is AED {slip.gross_pay:,.2f} gross and {slip.net_pay:,.2f} net.",
        *assessment["reasons"],
        _verdict(assessment),
        *(f"A reviewer accepted this problem: {problem}" for problem in state["problems"]),
    ]
    return {"summary": summary}


def _verdict(assessment: dict) -> str:
    failed = [check["rule"] for check in assessment.get("checks", []) if not check["passed"]]
    if assessment["within_policy"]:
        return "The application is within policy."
    return "The application is outside policy" + (f": {', '.join(failed)}." if failed else ".")


def officer_decision(state: State) -> State:
    answer = interrupt(
        {
            "kind": "decision",
            "summary": state["summary"],
            "assessment": state["assessment"],
            "accepted_problems": state["problems"],
        }
    )
    decision = OfficerDecision.model_validate(answer)
    return {
        "outcome": {
            "decision": decision.decision,
            "decided_by": decision.officer,
            "reason": decision.reason,
            "within_policy": state["assessment"]["within_policy"],
        }
    }


def _load(state: State) -> tuple[Application, Payslip, BankStatement]:
    return (
        Application.model_validate(state["application"]),
        Payslip.model_validate(state["payslip"]),
        BankStatement.model_validate(state["bank_statement"]),
    )


def build_graph(checkpointer: BaseCheckpointSaver) -> CompiledStateGraph:
    graph = StateGraph(State)
    graph.add_node(
        "read_document",
        read_document,
        retry_policy=RetryPolicy(max_attempts=3, retry_on=services.ServiceUnavailable),
    )
    graph.add_node("check_documents", check_documents)
    graph.add_node("review_documents", review_documents)
    graph.add_node("assess_application", assess_application)
    graph.add_node("summarise", summarise)
    graph.add_node("officer_decision", officer_decision)

    graph.add_conditional_edges(START, start_reading, ["read_document"])
    graph.add_edge("read_document", "check_documents")
    graph.add_edge("assess_application", "summarise")
    graph.add_edge("summarise", "officer_decision")
    graph.add_edge("officer_decision", END)
    return graph.compile(checkpointer=checkpointer)
