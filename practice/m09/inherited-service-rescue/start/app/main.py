# This service was inherited with defects on purpose. Every file that the previous team touched has this line.
"""Stockhouse 1.0: the stock of Lumen Supplies, with logs that follow each request."""
import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from functools import partial

from fastapi import FastAPI, Request, Response

from app import __version__, logs
from app.database import READY, build_engine, database_state
from app.errors import add_errors, unexpected
from app.limits import BodyLimit
from app.routes import private, public
from app.settings import Settings, load_settings


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or load_settings()
    logs.configure()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        app.state.engine = build_engine(settings.database_url)
        logs.record(logging.INFO, "started", version=__version__, environment="practice" if settings.practice else "shop")
        yield
        app.state.engine.dispose()
        logs.record(logging.INFO, "stopped")

    app = FastAPI(title="Stockhouse", version=__version__, lifespan=lifespan)
    add_errors(app)
    app.add_middleware(BodyLimit)
    app.add_middleware(logs.RequestLog, defect=partial(unexpected, debug=settings.debug))  # the last one added is the first to receive a request
    app.include_router(public)
    app.include_router(private)

    @app.get("/health")
    def health() -> dict[str, str]:
        """The process is alive. It does not ask the database."""
        return {"status": "ok", "version": __version__}

    @app.get("/ready", responses={503: {"description": "The database does not answer or has no tables yet"}})
    def ready(request: Request, response: Response) -> dict[str, str]:
        """The service can do its work now."""
        state = database_state(request.app.state.engine)
        if state != READY:
            response.status_code = 503
        return {"status": state}

    return app
