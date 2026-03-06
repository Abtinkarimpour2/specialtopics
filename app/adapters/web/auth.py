from fastapi import Header, HTTPException
from app.infra.settings import settings

def api_key_guard(x_api_key: str | None = Header(default=None, alias="X-API-Key")) -> str:
    if not x_api_key or x_api_key != settings.api_key:
        raise HTTPException(status_code=401, detail="Unauthorized (invalid or missing X-API-Key).")
    return x_api_key
