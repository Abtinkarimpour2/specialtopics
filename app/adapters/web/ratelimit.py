import time
from fastapi import HTTPException
from app.infra.settings import settings

_bucket = {}  # api_key -> list[timestamps]

def check_rate(api_key: str):
    now = time.time()
    window = 60.0
    limit = settings.rate_limit_per_minute

    ts = _bucket.get(api_key, [])
    ts = [t for t in ts if now - t < window]
    if len(ts) >= limit:
        raise HTTPException(status_code=429, detail="Too many requests (rate limit).")
    ts.append(now)
    _bucket[api_key] = ts
