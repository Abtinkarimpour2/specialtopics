import logging
from pythonjsonlogger import jsonlogger

def setup_json_logging():
    root = logging.getLogger()
    root.setLevel(logging.INFO)
    if root.handlers:
        return

    handler = logging.StreamHandler()
    formatter = jsonlogger.JsonFormatter(
        "%(asctime)s %(levelname)s %(name)s %(message)s %(request_id)s %(route)s %(method)s %(status)s %(latency_ms)s"
    )
    handler.setFormatter(formatter)
    root.addHandler(handler)
