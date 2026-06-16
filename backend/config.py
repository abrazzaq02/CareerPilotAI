from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "sqlite:///./careerpilot.db"
    jwt_secret: str = "change-this-secret"
    allowed_origins: str = "*"
    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"
    github_token: str | None = None
    jsearch_api_key: str | None = None
    adzuna_app_id: str | None = None
    adzuna_app_key: str | None = None
    sendgrid_api_key: str | None = None

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
