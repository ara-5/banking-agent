from decimal import Decimal
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Override any value with an environment variable, e.g. AGENT_ANNUAL_RATE=0.10."""

    model_config = SettingsConfigDict(env_prefix="AGENT_", env_file=".env", extra="ignore")

    intake_url: str = "http://localhost:8000"
    intake_timeout_s: float = 600
    data_dir: Path = Path("data")
    # Synthetic documents for "Try the sample application" on the home page.
    samples_dir: Path = Path(__file__).resolve().parent.parent / "samples"

    max_files: int = 4
    max_upload_bytes: int = 10 * 1024 * 1024

    # UAE Central Bank limits for personal loans, with their sources in POLICY.md.
    # A lender may set stricter limits, never looser ones. Have compliance confirm them.
    max_debt_ratio: Decimal = Decimal("0.50")  # all loan and card payments / salary
    retirement_debt_ratio: Decimal = Decimal("0.30")  # when the loan runs past retirement
    debt_ratio_income: Literal["gross", "net"] = "gross"
    max_salary_multiple: Decimal = Decimal("20")
    max_term_months: int = 48

    # The lender's own choices, not Central Bank rules.
    annual_rate: Decimal = Decimal("0.12")  # example rate, charged on the reducing balance
    salary_window_days: int = 7


settings = Settings()
