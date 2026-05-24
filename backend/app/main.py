from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.core.exceptions import ClosiraError, NotFoundError
from app.logging_config import configure_logging, get_logger
from app.routers import enquiry as enquiry_router
from app.routers import health as health_router

configure_logging()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    logger.info(
        "api.startup",
        app_name=settings.app_name,
        env=settings.app_env,
        default_tenant=settings.default_tenant_id,
    )
    yield
    logger.info("api.shutdown")


app = FastAPI(
    title="Closira API",
    description=(
        "REST API + async worker for Closira's inbound customer enquiry pipeline.\n\n"
        "**Channels supported:** WhatsApp, Email, Call.\n\n"
        "**Async processing:** New enquiries are matched to SOPs by a Celery worker. "
        "Unmatched enquiries are auto-escalated.\n\n"
        "Built as an internship take-home prototype — see README for stack rationale, "
        "trade-offs, and known limitations."
    ),
    version="0.1.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)


@app.exception_handler(NotFoundError)
async def not_found_handler(request: Request, exc: NotFoundError):
    logger.warning("api.not_found", path=request.url.path, detail=str(exc))
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"error": "not_found", "detail": str(exc)},
    )


@app.exception_handler(ClosiraError)
async def closira_error_handler(request: Request, exc: ClosiraError):
    logger.warning("api.business_error", path=request.url.path, detail=str(exc))
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"error": "business_error", "detail": str(exc)},
    )


@app.exception_handler(RequestValidationError)
async def validation_handler(request: Request, exc: RequestValidationError):
    logger.warning("api.validation_error", path=request.url.path, errors=exc.errors())
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"error": "validation_error", "detail": exc.errors()},
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception("api.unhandled_error", path=request.url.path, error=str(exc))
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"error": "internal_error", "detail": "An unexpected error occurred"},
    )


app.include_router(health_router.router)
app.include_router(enquiry_router.router)


@app.get(
    "/",
    tags=["meta"],
    summary="Root",
    description="Landing endpoint with pointers to the OpenAPI docs.",
)
def root() -> dict:
    return {
        "name": "Closira API",
        "version": "0.1.0",
        "docs": "/docs",
        "redoc": "/redoc",
    }