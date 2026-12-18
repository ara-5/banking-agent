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
