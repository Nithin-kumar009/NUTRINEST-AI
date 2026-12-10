from supabase import create_client, Client
from app.core.config import get_settings
import logging

logger = logging.getLogger(__name__)

_settings = get_settings()

# Admin client with service role key (backend only)
_supabase_admin: Client | None = None


def get_supabase_admin() -> Client:
    """Get Supabase admin client with service role key.

    Only use in backend code. Never expose to frontend.
    """
    global _supabase_admin
    if _supabase_admin is None:
        _supabase_admin = create_client(
            _settings.SUPABASE_URL,
            _settings.SUPABASE_SERVICE_ROLE_KEY,
        )
    return _supabase_admin


def get_supabase_anon() -> Client:
    """Get Supabase client with anon key.

    Safe for frontend use. Limited by RLS policies.
    """
    return create_client(
        _settings.SUPABASE_URL,
        _settings.SUPABASE_ANON_KEY,
    )