"""Milestone 0.6: the service in an image that runs the same in every environment."""
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response

from app import __version__
from app.database import READY, build_engine, database_state
from app.errors import add_errors
from app.limits import BodyLimit
from app.routes import private, public
from app.settings import Settings, load_settings


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or load_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        app.state.engine = build_engine(settings.database_url)
        yield
        app.state.engine.dispose()

    app = FastAPI(title="Stockhouse", version=__version__, lifespan=lifespan)
    add_errors(app)
    app.add_middleware(BodyLimit)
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
