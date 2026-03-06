from prometheus_client import Counter, Histogram

REQUESTS = Counter("studycoach_http_requests_total", "HTTP requests", ["method", "route", "status"])
LATENCY = Histogram("studycoach_http_request_duration_seconds", "Latency", ["method", "route"])
PLANS_CREATED = Counter("studycoach_plans_created_total", "Plans created")
BLOCKS_EMITTED = Counter("studycoach_blocks_emitted_total", "Blocks emitted", ["label"])
