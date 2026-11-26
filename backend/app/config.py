from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str
    frontend_url: str = "http://localhost:3000"
    demo_doctor_code: str = "demo-doctor"
    jwt_secret: str = ""
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    cookie_secure: bool = False
    enable_registration: bool = True
    demo_password: str = ""
    llm_provider: str = "groq"
    groq_api_key: str = ""
    llm_model: str = "openai/gpt-oss-20b"
    # Health-related community text is not sent externally unless explicitly enabled.
    llm_enabled: bool = False
    llm_timeout_seconds: float = Field(default=8.0, gt=0, le=30)
    risk_minimum_community_reports: int = Field(default=3, ge=1)
    risk_minimum_stock_reports: int = Field(default=3, ge=1)
    risk_community_window_days: int = Field(default=30, ge=1, le=365)
    risk_minimum_demand_records: int = Field(default=5, ge=1)
    risk_prescription_window_days: int = Field(default=30, ge=1, le=365)
    risk_stock_freshness_days: int = Field(default=30, ge=1, le=365)
    risk_weight_stock: float = Field(default=0.50, ge=0)
    risk_weight_community: float = Field(default=0.25, ge=0)
    risk_weight_demand: float = Field(default=0.25, ge=0)

    model_config = SettingsConfigDict(env_file=Path(__file__).resolve().parents[1] / ".env")


settings = Settings()  # pyright: ignore[reportCallIssue]
