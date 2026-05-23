from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Manufacturing QC API"
    environment: str = Field(default="local", validation_alias="APP_ENV")
    api_version: str = "0.1.0"
    database_url: str = Field(
        default="postgresql+psycopg://qc_user:qc_pass@localhost:5432/manufacturing_qc",
        validation_alias="DATABASE_URL",
    )
    redis_url: str = Field(default="redis://localhost:6379/0", validation_alias="REDIS_URL")
    minio_endpoint: str = Field(default="localhost:9000", validation_alias="MINIO_ENDPOINT")
    minio_access_key: str = Field(default="qc_admin", validation_alias="MINIO_ACCESS_KEY")
    minio_secret_key: str = Field(default="qc_secret123", validation_alias="MINIO_SECRET_KEY")
    minio_bucket: str = Field(default="qc-frames", validation_alias="MINIO_BUCKET")
    mediamtx_url: str = Field(default="http://localhost:8889", validation_alias="MEDIAMTX_URL")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
