import redis
from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_db
from app.schemas.enquiry import HealthResponse

router = APIRouter(tags=["meta"])

VERSION = "0.1.0"


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="API health & dependency status",
    description=(
        "Pings the database and Redis. Returns `status: ok` only when both are reachable; "
        "otherwise returns `status: degraded`. Useful for container orchestration health probes."
    ),
)
def health(db: Session = Depends(get_db)) -> HealthResponse:
    settings = get_settings()

    db_status = "connected"
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        db_status = "unreachable"

    redis_status = "connected"
    try:
        r = redis.from_url(settings.redis_url, socket_connect_timeout=2)
        r.ping()
    except Exception:
        redis_status = "unreachable"

    overall = "ok" if db_status == "connected" and redis_status == "connected" else "degraded"

    return HealthResponse(
        status=overall,
        database=db_status,
        redis=redis_status,
        version=VERSION,
    )