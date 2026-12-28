"""Every refusal has the same format, application/problem+json, also the ones that the framework creates."""
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from app import rules
from app.database import Unavailable

PROBLEMS = {
    rules.NotAuthenticated: ("not-authenticated", 401, "Log in first"),
    rules.NotAllowed: ("not-allowed", 403, "Not allowed"),
    rules.InvalidRequest: ("invalid-request", 422, "The request is not valid"),
    rules.NotFound: ("not-found", 404, "Not found"),
    rules.AlreadyExists: ("already-exists", 409, "It already exists"),
    rules.NotEnoughUnits: ("not-enough-units", 409, "Not enough units"),
    rules.ReservationClosed: ("reservation-closed", 409, "The reservation is closed"),
    rules.KeyReused: ("key-reused", 422, "The key belongs to another request"),
}


def problem(name: str, status: int, title: str, detail: str, **extra: object) -> JSONResponse:
    return JSONResponse({"type": "/problems/" + name, "title": title, "status": status, "detail": detail, **extra},
                        status, media_type="application/problem+json")


def refused(request: Request, error: rules.Refusal) -> JSONResponse:
    response = problem(*PROBLEMS[type(error)], error.detail, **error.extra)
    if response.status_code == 401:
        response.headers["WWW-Authenticate"] = "Bearer"
    return response


def invalid(request: Request, error: RequestValidationError) -> JSONResponse:
    # The place and the message are enough. The value that was sent does not come back.
    errors = [{"field": ".".join(map(str, one["loc"][1:])), "message": one["msg"]} for one in error.errors()]
    return problem(*PROBLEMS[rules.InvalidRequest], "Correct the fields listed in errors.", errors=errors)


def unavailable(request: Request, error: Unavailable) -> JSONResponse:
    return problem("unavailable", 503, "The service cannot work now", "Nothing was changed. Try again later.")


def from_the_framework(request: Request, error: HTTPException) -> JSONResponse:
    """An address or a method that does not exist. The status already says everything, so there is no type of its own."""
    return JSONResponse({"type": "about:blank", "title": error.detail, "status": error.status_code}, error.status_code,
                        headers=error.headers, media_type="application/problem+json")


def unexpected(request: Request, error: Exception) -> JSONResponse:
    """A defect of the service. The server writes the details in its log, and the client receives none of them."""
    return problem("internal", 500, "The service failed", "The failure was recorded. Trying again may not help.")


def add_errors(app: FastAPI) -> None:
    app.add_exception_handler(rules.Refusal, refused)
    app.add_exception_handler(RequestValidationError, invalid)
    app.add_exception_handler(Unavailable, unavailable)
    app.add_exception_handler(HTTPException, from_the_framework)
    app.add_exception_handler(Exception, unexpected)
