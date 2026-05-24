from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.logging_config import get_logger
from app.schemas.enquiry import (
    EnquiryCreate,
    EnquiryCreateResponse,
    EnquiryHistory,
    EscalateRequest,
    EscalateResponse,
    FollowUpCreate,
    FollowUpResponse,
)
from app.services.enquiry_service import (
    create_enquiry,
    escalate_enquiry,
    get_enquiry,
    schedule_followup,
)
from app.workers.tasks import process_enquiry, send_followup

router = APIRouter(prefix="/enquiry", tags=["enquiry"])
logger = get_logger(__name__)


@router.post(
    "",
    response_model=EnquiryCreateResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Create a new inbound enquiry",
    description=(
        "Persists the inbound enquiry, enqueues an async job that matches it to one of the "
        "configured SOPs (booking, pricing, complaint, after-hours, support), and returns "
        "immediately with the enquiry id. The caller should poll "
        "`GET /enquiry/{id}/history` for status updates."
    ),
    responses={
        202: {
            "description": "Enquiry accepted for async processing",
            "content": {
                "application/json": {
                    "example": {
                        "id": "enq_a3f2c1b8e9d4",
                        "status": "new",
                        "message": "Enquiry accepted, processing in background",
                    }
                }
            },
        },
        422: {"description": "Validation error on the request body"},
    },
)
def create(payload: EnquiryCreate, db: Session = Depends(get_db)) -> EnquiryCreateResponse:
    enquiry = create_enquiry(db, payload)
    process_enquiry.delay(enquiry.id)
    logger.info("api.enquiry.queued", enquiry_id=enquiry.id)
    return EnquiryCreateResponse(
        id=enquiry.id,
        status=enquiry.status,
        message="Enquiry accepted, processing in background",
    )


@router.post(
    "/{enquiry_id}/followup",
    response_model=FollowUpResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Schedule a follow-up",
    description=(
        "Schedules an outbound follow-up message to be sent after `delay_minutes`. "
        "The follow-up runs as a Celery task with a countdown; once it fires, an outbound "
        "AI message is appended to the conversation thread and a `follow_up_sent` event is logged."
    ),
    responses={
        201: {"description": "Follow-up scheduled"},
        404: {"description": "Enquiry not found"},
    },
)
def followup(
    enquiry_id: str,
    payload: FollowUpCreate,
    db: Session = Depends(get_db),
) -> FollowUpResponse:
    fup = schedule_followup(db, enquiry_id, payload)
    countdown_seconds = payload.delay_minutes * 60
    send_followup.apply_async(args=[fup.id], countdown=countdown_seconds)
    logger.info(
        "api.followup.queued",
        enquiry_id=enquiry_id,
        follow_up_id=fup.id,
        countdown_seconds=countdown_seconds,
    )
    return FollowUpResponse.model_validate(fup)


@router.post(
    "/{enquiry_id}/escalate",
    response_model=EscalateResponse,
    summary="Escalate to human agent",
    description=(
        "Marks the enquiry as escalated and stores the reason. Writes an `escalated` "
        "status event for the activity timeline. Idempotent: re-escalating updates the reason."
    ),
    responses={
        200: {"description": "Escalation recorded"},
        404: {"description": "Enquiry not found"},
    },
)
def escalate(
    enquiry_id: str,
    payload: EscalateRequest,
    db: Session = Depends(get_db),
) -> EscalateResponse:
    enquiry = escalate_enquiry(db, enquiry_id, payload)
    return EscalateResponse(
        id=enquiry.id,
        status=enquiry.status,
        escalation_reason=enquiry.escalation_reason or "",
    )


@router.get(
    "/{enquiry_id}/history",
    response_model=EnquiryHistory,
    summary="Get full enquiry history",
    description=(
        "Returns the enquiry metadata, the complete conversation thread (inbound + outbound), "
        "the status event timeline, and any scheduled follow-ups. This is the endpoint the "
        "mobile dashboard uses to render the conversation detail view."
    ),
    responses={
        200: {"description": "Full enquiry history"},
        404: {"description": "Enquiry not found"},
    },
)
def history(enquiry_id: str, db: Session = Depends(get_db)) -> EnquiryHistory:
    enquiry = get_enquiry(db, enquiry_id)
    return EnquiryHistory.model_validate(enquiry)