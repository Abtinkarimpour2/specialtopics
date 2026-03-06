import time
import uuid
import logging
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from app.adapters.web.metrics import REQUESTS, LATENCY

log = logging.getLogger("study-coach")

class AccessLogMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        request_id = request.headers.get("X-Request-Id") or str(uuid.uuid4())
        route = request.url.path
        method = request.method
        start = time.time()

        try:
            with LATENCY.labels(method=method, route=route).time():
                resp: Response = await call_next(request)
        except Exception:
            latency_ms = int((time.time() - start) * 1000)
            log.exception(
                "server_error",
                extra={"request_id": request_id, "route": route, "method": method, "status": 500, "latency_ms": latency_ms},
            )
            raise

        latency_ms = int((time.time() - start) * 1000)
        REQUESTS.labels(method=method, route=route, status=str(resp.status_code)).inc()
        log.info(
            "access",
            extra={"request_id": request_id, "route": route, "method": method, "status": resp.status_code, "latency_ms": latency_ms},
        )
        resp.headers["X-Request-Id"] = request_id
        return resp
