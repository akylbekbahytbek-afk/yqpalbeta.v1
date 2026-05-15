from pydantic import AliasChoices, Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache
from typing import List


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = Field(validation_alias=AliasChoices("DATABASE_URL", "BACKEND_DATABASE_URL"))
    
    # JWT
    JWT_SECRET: str = Field(min_length=32, validation_alias=AliasChoices("JWT_SECRET", "BACKEND_JWT_SECRET"))
    JWT_ALGORITHM: str = Field(default="HS256", validation_alias=AliasChoices("JWT_ALGORITHM", "BACKEND_JWT_ALGORITHM"))
    JWT_EXPIRATION_HOURS: int = Field(default=24, validation_alias=AliasChoices("JWT_EXPIRATION_HOURS", "BACKEND_JWT_EXPIRATION_HOURS"))
    
    # App
    DEBUG: bool = Field(default=False, validation_alias=AliasChoices("DEBUG", "BACKEND_DEBUG"))
    ENV: str = Field(default="development", validation_alias=AliasChoices("ENV", "BACKEND_ENV"))
    APP_NAME: str = "YqpalAI"
    APP_VERSION: str = "1.0.0"
    CORS_ORIGINS: str = Field(default="", validation_alias=AliasChoices("CORS_ORIGINS", "BACKEND_CORS_ORIGINS"))
    
    # OpenAI
    OPENAI_API_KEY: str = Field(default="", validation_alias=AliasChoices("OPENAI_API_KEY", "BACKEND_OPENAI_API_KEY"))

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True,
        extra="ignore",
    )

    @field_validator("DEBUG", mode="before")
    @classmethod
    def coerce_debug_aliases(cls, value):
        if isinstance(value, str):
            normalized = value.strip().lower()
            if normalized in {"release", "prod", "production"}:
                return False
            if normalized in {"debug", "dev", "development"}:
                return True
        return value

    @field_validator("JWT_SECRET")
    @classmethod
    def reject_placeholder_jwt_secret(cls, value: str) -> str:
        normalized = value.strip().lower()
        blocked = {
            "your-secret-key-change-in-production",
            "your-secret-key-change-in-production-at-least-32-chars",
            "your-super-secret-key-change-this-in-production-at-least-32-characters",
        }
        if normalized in blocked:
            raise ValueError("JWT_SECRET must be set to a unique secret from the environment")
        return value

    @field_validator("DATABASE_URL", mode="before")
    @classmethod
    def normalize_database_url(cls, value: str) -> str:
        if isinstance(value, str) and value.startswith("postgresql://"):
            return value.replace("postgresql://", "postgresql+psycopg://", 1)
        return value

    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]


@lru_cache()
def get_settings() -> Settings:
    return Settings()
