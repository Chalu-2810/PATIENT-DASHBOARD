import logging

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

from app.api.v1 import health
from app.api.v1.router import api_router
from app.core.config import get_settings

settings = get_settings()

logging.basicConfig(
    level=logging.INFO if settings.ENVIRONMENT == "production" else logging.DEBUG,
    format="%(asctime)s %(levelname)s %(name)s - %(message)s",
)
logger = logging.getLogger("patient_dashboard")

app = FastAPI(title="Patient Dashboard API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    # Covers 400/401/403/404/409 etc. raised deliberately throughout the app.
    logger.info("HTTPException %s on %s: %s", exc.status_code, request.url.path, exc.detail)
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    # 422 - Pydantic validation failures. Field-level detail is safe to
    # return (it's about the request shape, not server internals).
    logger.info("Validation error on %s: %s", request.url.path, exc.errors())
    return await request_validation_exception_handler(request, exc)


@app.exception_handler(IntegrityError)
async def integrity_error_handler(request: Request, exc: IntegrityError):
    # 409 - e.g. unique constraint violations (duplicate email, duplicate
    # patient_identifier). Logs the real DB error server-side but never
    # returns it to the client.
    logger.warning("IntegrityError on %s: %s", request.url.path, str(exc.orig))
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": "This operation conflicts with existing data (e.g. a duplicate value)."},
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    # 500 - catch-all. Full exception is logged server-side with a
    # traceback; the client only ever sees a generic message, never a
    # stack trace or internal detail.
    logger.exception("Unhandled exception on %s", request.url.path)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An unexpected error occurred. Please try again later."},
    )


app.include_router(health.router)  # unversioned: GET /health, per spec
app.include_router(api_router, prefix="/api/v1")


@app.get("/")
def root():
    return {"service": "patient-dashboard-api", "status": "running"}
