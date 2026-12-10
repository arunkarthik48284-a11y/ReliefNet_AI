from functools import lru_cache
from supabase import Client, create_client
from app.core.config import settings


def is_supabase_api_configured() -> bool:
    return bool(settings.SUPABASE_URL and (settings.SUPABASE_SERVICE_ROLE_KEY or settings.SUPABASE_ANON_KEY))


@lru_cache(maxsize=1)
def get_supabase_client() -> Client | None:
    """Return a cached official Supabase Python SDK client when credentials are configured."""
    if not is_supabase_api_configured():
        return None
    key = settings.SUPABASE_SERVICE_ROLE_KEY or settings.SUPABASE_ANON_KEY
    return create_client(settings.SUPABASE_URL, key)
