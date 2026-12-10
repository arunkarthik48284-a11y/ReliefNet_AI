import re
from urllib.parse import parse_qsl, quote, urlencode
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url

_PCT_ESCAPE_SPLIT_RE = re.compile(r"(%[0-9A-Fa-f]{2})")
_PLACEHOLDER_MARKERS = ("YOUR_DB_PASSWORD", "[YOUR-DB-PASSWORD]", "your-project-ref")


def _encode_password_if_needed(password: str) -> str:
    """Percent-encode raw characters while preserving existing valid %XX escapes."""
    if not password:
        return password
    parts = _PCT_ESCAPE_SPLIT_RE.split(password)
    return "".join(
        part if _PCT_ESCAPE_SPLIT_RE.fullmatch(part) else quote(part, safe="")
        for part in parts
    )


def normalize_database_url(raw_value: str) -> str:
    """Normalize and validate SUPABASE_DB_URL / DATABASE_URL without leaking secrets in errors."""
    cleaned = raw_value.strip()

    # Strip accidental KEY= prefix if pasted from a .env file into a dashboard field
    for prefix in ("SUPABASE_DB_URL=", "DATABASE_URL="):
        if cleaned.startswith(prefix):
            cleaned = cleaned[len(prefix) :].strip()

    # Strip matching surrounding single or double quotes
    if len(cleaned) >= 2 and cleaned[0] == cleaned[-1] and cleaned[0] in ('"', "'"):
        cleaned = cleaned[1:-1].strip()

    if not cleaned:
        return "sqlite+aiosqlite:///./reliefnet.db"

    if cleaned.startswith("sqlite"):
        return cleaned

    for marker in _PLACEHOLDER_MARKERS:
        if marker in cleaned:
            raise ValueError(
                f"Database URL configuration error: contains unreplaced placeholder '{marker}'. "
                "Set SUPABASE_DB_URL to your real Supabase Postgres connection string."
            )

    if cleaned.startswith("postgres://"):
        cleaned = cleaned.replace("postgres://", "postgresql+asyncpg://", 1)
    elif cleaned.startswith("postgresql://") and "+asyncpg" not in cleaned:
        cleaned = cleaned.replace("postgresql://", "postgresql+asyncpg://", 1)
    elif not cleaned.startswith("postgresql+asyncpg://"):
        scheme = cleaned.split("://", 1)[0] if "://" in cleaned else "<missing-scheme>"
        raise ValueError(
            f"Database URL configuration error: unsupported scheme '{scheme}'. "
            "Expected postgresql://, postgres://, or postgresql+asyncpg://."
        )

    scheme, rest = cleaned.split("://", 1)
    if "@" not in rest:
        raise ValueError(
            "Database URL configuration error: missing '@' separating credentials and host in SUPABASE_DB_URL."
        )

    userinfo, host_and_path = rest.rsplit("@", 1)
    if ":" in userinfo:
        user, password = userinfo.split(":", 1)
        safe_pw = _encode_password_if_needed(password)
        userinfo = f"{user}:{safe_pw}"

    # Strip sslmode query param if copied from libpq/Supabase UI (asyncpg rejects 'sslmode' kwarg)
    if "?" in host_and_path:
        host_path, query_str = host_and_path.split("?", 1)
        filtered_params = [(k, v) for k, v in parse_qsl(query_str, keep_blank_values=True) if k.lower() != "sslmode"]
        host_and_path = f"{host_path}?{urlencode(filtered_params)}" if filtered_params else host_path

    normalized = f"{scheme}://{userinfo}@{host_and_path}"

    try:
        parsed = make_url(normalized)
    except Exception as exc:
        raise ValueError(
            "Database URL configuration error: SUPABASE_DB_URL could not be parsed. "
            "Verify format postgresql://postgres.<project-ref>:<password>@<pooler-host>:6543/postgres "
            "with no surrounding quotes."
        ) from exc

    if not parsed.host or not parsed.database:
        raise ValueError(
            "Database URL configuration error: SUPABASE_DB_URL must include both a valid host and database name."
        )

    return normalized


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

    # CORS / Frontend Origins
    FRONTEND_URL: str = ""
    CORS_ORIGINS: list[str] | str = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
    ]
    CORS_ORIGIN_REGEX: str = r"^https://[a-zA-Z0-9-]+\.vercel\.app$"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def effective_database_url(self) -> str:
        """Return validated async SQLAlchemy URL preferring Supabase Postgres, with SQLite fallback."""
        raw = self.SUPABASE_DB_URL.strip() or self.DATABASE_URL.strip()
        return normalize_database_url(raw)

    @property
    def is_supabase_db(self) -> bool:
        return self.effective_database_url.startswith("postgresql+asyncpg://")

    @property
    def allowed_origins(self) -> list[str]:
        origins: list[str] = []
        if isinstance(self.CORS_ORIGINS, str):
            origins.extend(o.strip().rstrip("/") for o in self.CORS_ORIGINS.split(",") if o.strip())
        else:
            origins.extend(o.strip().rstrip("/") for o in self.CORS_ORIGINS if o.strip())

        if self.FRONTEND_URL.strip():
            fe = self.FRONTEND_URL.strip().rstrip("/")
            if fe not in origins:
                origins.append(fe)
        return origins


settings = Settings()
