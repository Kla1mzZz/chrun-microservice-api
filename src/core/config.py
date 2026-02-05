from pydantic_settings import BaseSettings, SettingsConfigDict


class Config(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    threshold: float = 0.5
    model_path: str = "artifacts/churn_model_v1.pkl"

    redis_url: str = "redis://redis:6379/0"
    redis_ttl_seconds: int = 300


config = Config()
