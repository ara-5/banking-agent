"""HTTP API: start an application, see where it is, and answer when it stops for a person."""

import logging
import sqlite3
import threading
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from decimal import Decimal
from pathlib import Path
from typing import Annotated, Any, Literal
from uuid import UUID, uuid4

from fastapi import BackgroundTasks, FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph.state import CompiledStateGraph
from langgraph.types import Command
from pydantic import ValidationError

from agent.config import settings
from agent.graph import build_graph
from agent.models import Application, DocumentReview, OfficerDecision

log = logging.getLogger(__name__)


class Runner:
    """Runs the graph, at most once at a time for each application."""

    def __init__(self, graph: CompiledStateGraph) -> None:
        self.graph = graph
        self._active: set[str] = set()
        self._lock = threading.Lock()

    def claim(self, app_id: str) -> None:
        with self._lock:
            if app_id in self._active:
                raise HTTPException(409, "This application is still being processed.")
            self._active.add(app_id)

    def release(self, app_id: str) -> None:
        with self._lock:
            self._active.discard(app_id)

    def run(self, app_id: str, graph_input: Any) -> None:
        """Expects a claim, and gives it back at the end."""
        try:
            self.graph.invoke(graph_input, _config(app_id))
        except Exception:
            # Finished steps are saved, so POST /retry carries on from the failed one.
            log.exception("Application %s stopped with an error", app_id)
        finally:
            self.release(app_id)

    def view(self, app_id: str) -> dict:
        # Read this first: if the run ends in between, we report "processing" once too often,
        # which is harmless, and never a false "failed".
        active = app_id in self._active
        snapshot = self.graph.get_state(_config(app_id))
        if not snapshot.values and not active:
            raise HTTPException(404, "There is no such application.")

        waiting_for = None
        if active:
            status = "processing"
        elif snapshot.interrupts:
            status, waiting_for = "waiting", snapshot.interrupts[0].value
        elif snapshot.next:
            status = "failed"
        else:
            status = "done"
        values = snapshot.values
        progress = None
        if active:  # which step runs next, so a screen can show where the agent is
            progress = {
                "next": list(snapshot.next),
                "documents_read": len(values.get("documents", [])),
                "files": len(values.get("files", [])),
            }
        return {
            "id": app_id,
            "status": status,
            "waiting_for": waiting_for,
            "outcome": values.get("outcome"),
            "reviews": values.get("reviews", []),
            "application": values.get("application"),
            "assessment": values.get("assessment"),
            "progress": progress,
        }


def _config(app_id: str) -> dict:
    return {"configurable": {"thread_id": app_id}}


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(settings.data_dir / "agent.sqlite", check_same_thread=False)
    try:
        app.state.runner = Runner(build_graph(SqliteSaver(connection)))
        yield
    finally:
        connection.close()


app = FastAPI(title="Banking agent", version="0.1.0", lifespan=lifespan)
_PAGE = Path(__file__).parent / "static" / "index.html"


@app.get("/", include_in_schema=False)
def home() -> FileResponse:
    return FileResponse(_PAGE, media_type="text/html")


@app.post("/applications", status_code=202)
def create_application(
    request: Request,
    background: BackgroundTasks,
    applicant_name: Annotated[str, Form()],
    amount: Annotated[Decimal, Form()],
    term_months: Annotated[int, Form()],
    files: Annotated[list[UploadFile], File(description="A payslip and a bank statement")],
    existing_monthly_debt: Annotated[Decimal, Form()] = Decimal(0),
    months_to_retirement: Annotated[int | None, Form()] = None,
) -> dict:
    try:
        application = Application(
            applicant_name=applicant_name,
            amount=amount,
            term_months=term_months,
            existing_monthly_debt=existing_monthly_debt,
            months_to_retirement=months_to_retirement,
        )
    except ValidationError as exc:
        raise RequestValidationError(exc.errors(include_context=False)) from exc
    if len(files) > settings.max_files:
        raise HTTPException(422, f"Send at most {settings.max_files} files.")

    contents = [file.file.read(settings.max_upload_bytes + 1) for file in files]
    if any(len(content) > settings.max_upload_bytes for content in contents):
        raise HTTPException(413, f"The limit is {settings.max_upload_bytes // 1024**2} MB a file.")
    return _start(request, background, application, contents)


_SAMPLE_STATEMENTS = {"clean": "bank_statement.pdf", "tampered": "bank_statement_tampered.png"}


@app.post("/demo/applications", status_code=202)
def create_sample_application(
    request: Request, background: BackgroundTasks, statement: Literal["clean", "tampered"]
) -> dict:
    """The same application as the README, on the synthetic documents in samples/."""
    application = Application(applicant_name="Asha Verma", amount=Decimal(300000), term_months=24)
    names = ["payslip.png", _SAMPLE_STATEMENTS[statement]]
    contents = [(settings.samples_dir / name).read_bytes() for name in names]
    return _start(request, background, application, contents)


def _start(
    request: Request, background: BackgroundTasks, application: Application, contents: list[bytes]
) -> dict:
    app_id = str(uuid4())
    folder = settings.data_dir / "uploads" / app_id
    folder.mkdir(parents=True)
    paths = []
    for number, content in enumerate(contents, start=1):
        path = folder / f"document-{number}"  # never use a name that the client chose
        path.write_bytes(content)
        paths.append(str(path.resolve()))

    runner: Runner = request.app.state.runner
    runner.claim(app_id)
    background.add_task(
        runner.run, app_id, {"application": application.model_dump(mode="json"), "files": paths}
    )
    return {"id": app_id, "status": "processing"}


@app.get("/applications/{app_id}")
def get_application(request: Request, app_id: UUID) -> dict:
    return request.app.state.runner.view(str(app_id))


@app.post("/applications/{app_id}/document-review", status_code=202)
def review_documents(
    request: Request, background: BackgroundTasks, app_id: UUID, review: DocumentReview
) -> dict:
    return _answer(request, background, str(app_id), "document_review", review)


@app.post("/applications/{app_id}/decision", status_code=202)
def decide(
    request: Request, background: BackgroundTasks, app_id: UUID, decision: OfficerDecision
) -> dict:
    return _answer(request, background, str(app_id), "decision", decision)


@app.post("/applications/{app_id}/retry", status_code=202)
def retry(request: Request, background: BackgroundTasks, app_id: UUID) -> dict:
    """Carry on after an error, for example when BankDoc AI was not running."""
    runner: Runner = request.app.state.runner
    key = str(app_id)
    if runner.view(key)["status"] != "failed":
        raise HTTPException(409, "Only a failed application can be retried.")
    runner.claim(key)
    background.add_task(runner.run, key, None)
    return {"id": key, "status": "processing"}


def _answer(
    request: Request,
    background: BackgroundTasks,
    app_id: str,
    kind: str,
    answer: DocumentReview | OfficerDecision,
) -> dict:
    runner: Runner = request.app.state.runner
    runner.view(app_id)  # 404 if unknown
    runner.claim(app_id)
    try:
        # Check after claiming, so that two quick answers cannot both get through.
        interrupts = runner.graph.get_state(_config(app_id)).interrupts
        waiting_for = interrupts[0].value if interrupts else {}
        if waiting_for.get("kind") != kind:
            raise HTTPException(409, f"This application is not waiting for a {kind}.")
        if getattr(answer, "action", "") == "accept" and not waiting_for["can_accept"]:
            raise HTTPException(409, "A document is missing, so there is nothing to accept.")
    except BaseException:
        runner.release(app_id)
        raise
    background.add_task(runner.run, app_id, Command(resume=answer.model_dump(mode="json")))
    return {"id": app_id, "status": "processing"}
