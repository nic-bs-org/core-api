from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="CORE_", env_file=".env", extra="ignore")

    env: str = "development"
    database_url: str = "sqlite:///./core.db"
    redis_url: str | None = None
    rate_quote_ttl_seconds: int = 300
    default_currency: str = "USD"


@lru_cache
def get_settings() -> Settings:
    return Settings()
