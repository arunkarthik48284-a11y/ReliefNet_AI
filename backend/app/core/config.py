from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables (Supabase-first)."""

    APP_NAME: str = "ReliefNet AI"
    ENVIRONMENT: str = "development"

    # Supabase Project Credentials
    SUPABASE_URL: str = ""
    SUPABASE_ANON_KEY: str = ""
    SUPABASE_SERVICE_ROLE_KEY: str = ""

    # Supabase Postgres Connection String:
    # postgresql://postgres.[PROJECT_REF]:[PASSWORD]@aws-0-[REGION].pooler.supabase.com:6543/postgres
    SUPABASE_DB_URL: str = ""
    DATABASE_URL: str = ""

    # Gemini AI API Key (Optional: falls back to deterministic policy reasoning if unset)
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.5-flash"

    # External Services
    OSRM_BASE_URL: str = "https://router.project-osrm.org"
    OPEN_METEO_URL: str = "https://api.open-meteo.com/v1/forecast"
    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:4173"]

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def effective_database_url(self) -> str:
        """Return async SQLAlchemy URL preferring Supabase Postgres, with local SQLite fallback."""
        raw = (self.SUPABASE_DB_URL or self.DATABASE_URL).strip()
        if not raw:
            return "sqlite+aiosqlite:///./reliefnet.db"
        if raw.startswith("postgres://"):
            return raw.replace("postgres://", "postgresql+asyncpg://", 1)
        if raw.startswith("postgresql://") and "+asyncpg" not in raw:
            return raw.replace("postgresql://", "postgresql+asyncpg://", 1)
        return raw

    @property
    def is_supabase_db(self) -> bool:
        return self.effective_database_url.startswith("postgresql+asyncpg://")


settings = Settings()
