"""Application configuration using Pydantic Settings."""

from typing import List, Optional

from pydantic import Field, PostgresDsn, RedisDsn, validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """CareerKundi application settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_name: str = Field(default="CareerKundi", alias="APP_NAME")
    app_env: str = Field(default="development", alias="APP_ENV")
    debug: bool = Field(default=False, alias="DEBUG")
    secret_key: str = Field(..., alias="SECRET_KEY")
    encryption_key: str = Field(..., alias="ENCRYPTION_KEY")
    api_v1_prefix: str = Field(default="/api/v1", alias="API_V1_PREFIX")

    # Database
    database_url: PostgresDsn = Field(..., alias="DATABASE_URL")

    # Redis
    redis_url: RedisDsn = Field(..., alias="REDIS_URL")
    redis_cache_db: int = Field(default=1, alias="REDIS_CACHE_DB")
    redis_rate_limit_db: int = Field(default=2, alias="REDIS_RATE_LIMIT_DB")

    # Vector DB
    vector_db_host: str = Field(default="localhost", alias="VECTOR_DB_HOST")
    vector_db_port: int = Field(default=8000, alias="VECTOR_DB_PORT")
    vector_db_collection: str = Field(default="careerkundi_knowledge", alias="VECTOR_DB_COLLECTION")

    # AI / LLM
    gemini_api_key: str = Field(..., alias="GEMINI_API_KEY")
    gemini_api_key_fallback: Optional[str] = Field(default=None, alias="GEMINI_API_KEY_FALLBACK")
    gemini_model_flash: str = Field(default="gemini-3.5-flash", alias="GEMINI_MODEL_FLASH")
    gemini_model_pro: str = Field(default="gemini-3.1-pro", alias="GEMINI_MODEL_PRO")
    gemini_model_lite: str = Field(default="gemini-3.1-flash-lite", alias="GEMINI_MODEL_LITE")

    # Search APIs
    serp_api_key: Optional[str] = Field(default=None, alias="SERP_API_KEY")
    brave_api_key: Optional[str] = Field(default=None, alias="BRAVE_API_KEY")

    # MCP
    mcp_port: int = Field(default=3001, alias="MCP_PORT")
    mcp_host: str = Field(default="0.0.0.0", alias="MCP_HOST")

    # Celery
    celery_broker_url: str = Field(..., alias="CELERY_BROKER_URL")
    celery_result_backend: str = Field(..., alias="CELERY_RESULT_BACKEND")
    celery_task_always_eager: bool = Field(default=False, alias="CELERY_TASK_ALWAYS_EAGER")

    # Security
    jwt_algorithm: str = Field(default="HS256", alias="JWT_ALGORITHM")
    jwt_access_token_expire_minutes: int = Field(default=15, alias="JWT_ACCESS_TOKEN_EXPIRE_MINUTES")
    jwt_refresh_token_expire_days: int = Field(default=7, alias="JWT_REFRESH_TOKEN_EXPIRE_DAYS")
    password_min_length: int = Field(default=8, alias="PASSWORD_MIN_LENGTH")

    # Rate Limiting
    rate_limit_general: int = Field(default=100, alias="RATE_LIMIT_GENERAL")
    rate_limit_auth: int = Field(default=5, alias="RATE_LIMIT_AUTH")
    rate_limit_window_seconds: int = Field(default=60, alias="RATE_LIMIT_WINDOW_SECONDS")

    # Frontend / CORS
    frontend_url: str = Field(default="http://localhost:3000", alias="FRONTEND_URL")
    allowed_origins: str = Field(default="http://localhost:3000", alias="ALLOWED_ORIGINS")

    @validator("allowed_origins", pre=True)
    @classmethod
    def parse_allowed_origins(cls, v: str) -> List[str]:
        """Parse comma-separated origins into list."""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v

    # Logging
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    log_format: str = Field(default="json", alias="LOG_FORMAT")

    # Feature Flags
    enable_websocket: bool = Field(default=True, alias="ENABLE_WEBSOCKET")
    enable_agent_swarm: bool = Field(default=True, alias="ENABLE_AGENT_SWARM")

    @property
    def async_database_url(self) -> str:
        """Return database URL ensuring asyncpg driver."""
        url = str(self.database_url)
        if url.startswith("postgresql://"):
            return url.replace("postgresql://", "postgresql+asyncpg://", 1)
        return url

    @property
    def sync_database_url(self) -> str:
        """Return synchronous database URL for Alembic."""
        url = str(self.database_url)
        if url.startswith("postgresql+asyncpg://"):
            return url.replace("postgresql+asyncpg://", "postgresql://", 1)
        return url


settings = Settings()
