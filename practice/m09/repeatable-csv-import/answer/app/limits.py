"""Refuse a body that is too large before reading it."""
from starlette.types import ASGIApp, Receive, Scope, Send

from app.errors import problem

LARGEST = 16 * 1024
LARGEST_FILE = 256 * 1024  # only for the operation that receives a file


class BodyLimit:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        refusal = None
        if scope["type"] == "http":
            headers = dict(scope["headers"])
            limit = LARGEST_FILE if scope["path"] == "/imports" else LARGEST
            if b"transfer-encoding" in headers:
                refusal = problem("length-required", 411, "The size is missing", "Send the header Content-Length.")
            elif int(headers.get(b"content-length", b"0")) > limit:
                refusal = problem("too-large", 413, "The body is too large", f"The limit is {limit} bytes.")
        await (refusal or self.app)(scope, receive, send)
