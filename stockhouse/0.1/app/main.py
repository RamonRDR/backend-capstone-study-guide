"""Milestone 0.1: the service starts, says which version it is and whether it can work."""
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response

from app import __version__
from app.database import build_engine, is_ready
from app.settings import Settings, load_settings


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or load_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        app.state.engine = build_engine(settings.database_url)
        yield
        app.state.engine.dispose()

    app = FastAPI(title="Stockhouse", version=__version__, lifespan=lifespan)

    @app.get("/health")
    def health() -> dict[str, str]:
        """The process is alive. It does not ask the database."""
        return {"status": "ok", "version": __version__}

    @app.get("/ready", responses={503: {"description": "The database does not answer"}})
    def ready(request: Request, response: Response) -> dict[str, str]:
        """The service can do its work now."""
        if is_ready(request.app.state.engine):
            return {"status": "ready"}
        response.status_code = 503
        return {"status": "database unavailable"}

    return app
