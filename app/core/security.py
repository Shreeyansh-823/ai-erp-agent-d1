import httpx
import time
from app.core.config import get_settings

_token_cache: dict = {"token": None, "expires_at": 0}


async def get_bc_access_token() -> str | None:
    """
    Fetch (or return cached) OAuth2 token from Microsoft Entra ID.
    Returns None when BC is not configured (demo mode).
    """
    settings = get_settings()
    if not settings.bc_configured:
        return None

    now = time.time()
    if _token_cache["token"] and now < _token_cache["expires_at"] - 60:
        return _token_cache["token"]

    url = (
        f"https://login.microsoftonline.com/{settings.BC_TENANT_ID}"
        "/oauth2/v2.0/token"
    )
    data = {
        "grant_type": "client_credentials",
        "client_id": settings.BC_CLIENT_ID,
        "client_secret": settings.BC_CLIENT_SECRET,
        "scope": "https://api.businesscentral.dynamics.com/.default",
    }
    async with httpx.AsyncClient() as client:
        resp = await client.post(url, data=data, timeout=15)
        resp.raise_for_status()
        payload = resp.json()

    _token_cache["token"] = payload["access_token"]
    _token_cache["expires_at"] = now + payload.get("expires_in", 3600)
    return _token_cache["token"]
