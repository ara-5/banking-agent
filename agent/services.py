"""The client for BankDoc AI, which reads the documents."""

from pathlib import Path

import httpx

from agent.config import settings


class ServiceUnavailable(RuntimeError):
    """Worth trying again later."""


def read_document(path: Path) -> dict:
    """Return the BankDoc AI result. A refused file comes back as an unsupported document."""
    try:
        response = httpx.post(
            f"{settings.intake_url}/documents/extract",
            files={"file": ("document", path.read_bytes())},
            timeout=settings.intake_timeout_s,
        )
    except httpx.HTTPError as exc:
        raise ServiceUnavailable(f"Cannot reach BankDoc AI at {settings.intake_url}.") from exc
    if response.status_code >= 500:
        raise ServiceUnavailable(f"BankDoc AI answered {response.status_code}.")
    if response.is_error:
        detail = response.json().get("detail", "The file was refused.")
        return {
            "status": "unsupported",
            "document_type": "other",
            "data": None,
            "issues": [{"code": "refused", "message": str(detail)}],
        }
    return response.json()
