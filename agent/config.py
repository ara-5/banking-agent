from decimal import Decimal
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Override any value with an environment variable, e.g. AGENT_ANNUAL_RATE=0.10."""

    model_config = SettingsConfigDict(env_prefix="AGENT_", env_file=".env", extra="ignore")

    intake_url: str = "http://localhost:8000"
    intake_timeout_s: float = 600
    data_dir: Path = Path("data")

    max_files: int = 4
    max_upload_bytes: int = 10 * 1024 * 1024

    # Example policy. Replace these with your lender's real rules.
    annual_rate: Decimal = Decimal("0.12")
    max_debt_ratio: Decimal = Decimal("0.40")
    salary_window_days: int = 7


settings = Settings()
