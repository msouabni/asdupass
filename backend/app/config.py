"""Settings loaded from environment, with sensible V0 defaults."""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Database
    database_url: str = "sqlite:///./asdupass.db"

    # API
    api_title: str = "asdupass API"
    api_version: str = "0.0.1"
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]

    # Auth (V0: 2-account fixed)
    parent_username: str = "parent"
    parent_password: str = "change-me"  # noqa: S105 — V0 demo
    student_username: str = "student"
    student_password: str = "change-me"  # noqa: S105 — V0 demo

    # Solver
    solver_horizon_days: int = 28
    solver_timeout_seconds: float = 2.0

    # Paths
    data_dir: Path = Path("./data")


settings = Settings()
