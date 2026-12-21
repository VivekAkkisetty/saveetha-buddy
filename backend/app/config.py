from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: str = "development"
    app_name: str = "Saveetha Buddy API"
    app_version: str = "0.1.0"
    log_level: str = "INFO"
    allowed_origins: str = "http://localhost:3000,http://127.0.0.1:3000"

    # Server-side provider keys (optional until Phases 03–09)
    gemini_api_key: str | None = None
    gemini_chat_model: str | None = None
    gemini_embedding_model: str | None = None
    qdrant_local_path: str = "data/qdrant_local"
    qdrant_url: str | None = None
    qdrant_api_key: str | None = None
    qdrant_collection: str = "saveetha_buddy_docs"
    supabase_url: str | None = None
    supabase_anon_key: str | None = None
    supabase_service_role_key: str | None = None

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.allowed_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
