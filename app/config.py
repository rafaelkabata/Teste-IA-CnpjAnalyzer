"""
Application configuration using Pydantic Settings
Environment variables loaded from .env file
"""
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # Application
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    # API
    API_BASE_URL: str = "http://localhost:8000"
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:3001"]

    # Database
    DATABASE_URL: str = "postgresql://user:password@localhost:5432/cnpj_analyzer"

    # External APIs
    API_CNPJ_BASE_URL: str = "https://open.cnpja.com"
    EMEC_BASE_URL: str = "https://emec.mec.gov.br"

    # LLM APIs
    ANTHROPIC_API_KEY: str = ""
    OPENAI_API_KEY: str = ""
    LLM_MODEL_PRIMARY: str = "claude-haiku-20240307"
    LLM_MODEL_FALLBACK: str = "gpt-4-mini"
    LLM_MAX_TOKENS: int = 150
    LLM_TEMPERATURE: float = 0.7

    # AWS S3 (for PDF storage)
    S3_BUCKET_NAME: str = ""
    S3_ACCESS_KEY: str = ""
    S3_SECRET_KEY: str = ""
    S3_REGION: str = "us-east-1"
    S3_ENDPOINT_URL: str = "https://s3.amazonaws.com"

    # Authentication
    JWT_SECRET_KEY: str = "your-secret-key-here-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 10
    RATE_LIMIT_ANALYZE: int = 10
    RATE_LIMIT_OTHER: int = 60

    # Monitoring
    SENTRY_DSN: str = ""

    # PDF Generation
    PRINCIPIA_LOGO_PATH: str = "assets/logo.png"

    # File paths
    PROMPT_TEMPLATE_DIR: str = "app/prompts"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
    )


# Global settings instance
settings = Settings()
