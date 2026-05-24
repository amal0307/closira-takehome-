from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from app.config import get_settings
from app.core.exceptions import NotFoundError
from app.logging_config import get_logger
from app.models.enquiry import (
    Enquiry,
    ConversationMessage,
    StatusEvent,
    FollowUp,
    MessageDirection,
    MessageSender,
    Status,
    FollowUpStatus,
)
from app.schemas.enquiry import EnquiryCreate, FollowUpCreate, EscalateRequest

logger = get_logger(__name__)


def create_enquiry(db: Session, payload: EnquiryCreate) -> Enquiry:
    settings = get_settings()
    tenant_id = payload.tenant_id or settings.default_tenant_id

    enquiry = Enquiry(
        tenant_id=tenant_id,
        customer_name=payload.customer_name,
        channel=payload.channel,
        initial_message=payload.message,
        status=Status.new,
    )
    db.add(enquiry)
    db.flush()

    db.add(ConversationMessage(
        enquiry_id=enquiry.id,
        direction=MessageDirection.inbound,
        sender=MessageSender.customer,
        content=payload.message,
    ))

    db.add(StatusEvent(
        enquiry_id=enquiry.id,
        event_type="created",
        description=f"Enquiry created via {enquiry.channel.value}",
        meta={"channel": enquiry.channel.value, "tenant_id": tenant_id},
    ))

    db.commit()
    db.refresh(enquiry)

    logger.info(
        "enquiry.created",
        enquiry_id=enquiry.id,
        tenant_id=tenant_id,
        channel=enquiry.channel.value,
    )
    return enquiry


def get_enquiry(db: Session, enquiry_id: str) -> Enquiry:
    enquiry = db.query(Enquiry).filter(Enquiry.id == enquiry_id).first()
    if enquiry is None:
        raise NotFoundError(f"Enquiry {enquiry_id} not found")
    return enquiry


def escalate_enquiry(db: Session, enquiry_id: str, payload: EscalateRequest) -> Enquiry:
    enquiry = get_enquiry(db, enquiry_id)

    enquiry.status = Status.escalated
    enquiry.escalation_reason = payload.reason

    db.add(StatusEvent(
        enquiry_id=enquiry.id,
        event_type="escalated",
        description=f"Escalated to human agent: {payload.reason}",
        meta={"reason": payload.reason, "trigger": "manual"},
    ))

    db.commit()
    db.refresh(enquiry)

    logger.info("enquiry.escalated", enquiry_id=enquiry.id, reason=payload.reason)
    return enquiry


def schedule_followup(db: Session, enquiry_id: str, payload: FollowUpCreate) -> FollowUp:
    enquiry = get_enquiry(db, enquiry_id)

    scheduled_for = datetime.utcnow() + timedelta(minutes=payload.delay_minutes)

    fup = FollowUp(
        enquiry_id=enquiry.id,
        scheduled_for=scheduled_for,
        message_template=payload.message_template,
        status=FollowUpStatus.pending,
    )
    db.add(fup)
    db.flush()

    db.add(StatusEvent(
        enquiry_id=enquiry.id,
        event_type="follow_up_scheduled",
        description=f"Follow-up scheduled for {scheduled_for.isoformat()}",
        meta={
            "follow_up_id": fup.id,
            "delay_minutes": payload.delay_minutes,
            "scheduled_for": scheduled_for.isoformat(),
        },
    ))

    db.commit()
    db.refresh(fup)

    logger.info(
        "enquiry.followup_scheduled",
        enquiry_id=enquiry.id,
        follow_up_id=fup.id,
        scheduled_for=scheduled_for.isoformat(),
    )
    return fup


def apply_sop_match(
    db: Session,
    enquiry_id: str,
    sop_key: str,
    sop_label: str,
    suggested_response: str,
) -> Enquiry:
    """Called by the Celery worker once SOP matching succeeds."""
    enquiry = get_enquiry(db, enquiry_id)

    enquiry.matched_sop_key = sop_key
    enquiry.matched_sop_label = sop_label
    enquiry.suggested_response = suggested_response
    enquiry.status = Status.qualified

    db.add(ConversationMessage(
        enquiry_id=enquiry.id,
        direction=MessageDirection.outbound,
        sender=MessageSender.ai,
        content=suggested_response,
    ))

    db.add(StatusEvent(
        enquiry_id=enquiry.id,
        event_type="sop_matched",
        description=f"Matched SOP: {sop_label}",
        meta={"sop_key": sop_key, "sop_label": sop_label},
    ))

    db.commit()
    db.refresh(enquiry)

    logger.info(
        "enquiry.sop_matched",
        enquiry_id=enquiry.id,
        sop_key=sop_key,
    )
    return enquiry


def auto_escalate_no_match(db: Session, enquiry_id: str) -> Enquiry:
    """Called by the Celery worker when no SOP matches the inbound message."""
    enquiry = get_enquiry(db, enquiry_id)

    enquiry.status = Status.escalated
    enquiry.escalation_reason = (
        "No matching SOP found for inbound message — routed to human agent for review."
    )

    db.add(StatusEvent(
        enquiry_id=enquiry.id,
        event_type="escalated",
        description="Auto-escalated: no SOP match",
        meta={"trigger": "auto", "reason": "no_sop_match"},
    ))

    db.commit()
    db.refresh(enquiry)

    logger.info("enquiry.auto_escalated", enquiry_id=enquiry.id, reason="no_sop_match")
    return enquiry