"""One line of JSON for each request, and one more for each failure inside it. The number of the request joins them.

A line never has a body, a header, the values of an address or the name of a person: only the number of who called.
"""
import json
import logging
import secrets
import sys
import time
import traceback
from collections.abc import Callable
from contextvars import ContextVar
from datetime import UTC, datetime
from pathlib import Path

from starlette.datastructures import MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

HEADER = "X-Request-ID"
QUIET = {"/health", "/ready"}  # asked every few seconds: only their failures are news
request_id: ContextVar[str | None] = ContextVar("request_id", default=None)
logger = logging.getLogger("stockhouse")


class JsonLine(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        moment = datetime.fromtimestamp(record.created, UTC).isoformat(timespec="milliseconds")
        line = {"time": moment, "level": record.levelname.lower(), "event": record.getMessage(),
                "request": request_id.get(), **getattr(record, "fields", {})}
        return json.dumps({name: value for name, value in line.items() if value is not None})


def configure() -> None:
    """Write to the output of the process. Whoever runs the service decides where it goes."""
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JsonLine())
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)


def record(level: int, event: str, **fields: object) -> None:
    logger.log(level, event, extra={"fields": fields})


class RequestLog:
    """The outermost layer, so that it also sees what the other ones refuse."""

    def __init__(self, app: ASGIApp, defect: Callable[[Exception], ASGIApp]) -> None:
        self.app, self.defect = app, defect

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        # The number is always ours. One that the client chose could repeat, or carry something into the log.
        number = secrets.token_hex(8)
        token, start, status = request_id.set(number), time.perf_counter(), None

        async def send_with_number(message: Message) -> None:
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
                MutableHeaders(scope=message)[HEADER] = number
            await send(message)

        try:
            await self.app(scope, receive, send_with_number)
        except Exception as error:
            if status is not None:
                raise  # the answer had already begun, and nothing can replace it
            await self.defect(error)(scope, receive, send_with_number)
        finally:
            status = status or 500  # the request ended without an answer
            # The pattern of the route, such as /products/{sku}. An unknown address has none, and is not copied here.
            route = getattr(scope.get("route"), "path", None)
            if status >= 400 or route not in QUIET:
                record(logging.ERROR if status >= 500 else logging.INFO, "request", method=scope["method"], route=route,
                       status=status, ms=round((time.perf_counter() - start) * 1000), user=scope.get("user_id"))
            request_id.reset(token)


def where(error: BaseException) -> str:
    """The lines of this project that the error crossed, without its message, which could repeat a value that someone sent."""
    here = Path(__file__).parent
    lines = [line for line in traceback.extract_tb(error.__traceback__) if Path(line.filename).parent == here]
    return " > ".join(f"{Path(line.filename).name}:{line.lineno}" for line in lines if line.name != "__call__")
