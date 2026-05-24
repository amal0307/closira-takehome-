from app.celery_app import celery
from app.database import SessionLocal
from app.logging_config import configure_logging, get_logger
from app.models.enquiry import (
    Enquiry,
    FollowUp,
    ConversationMessage,
    StatusEvent,
    MessageDirection,
    MessageSender,
    FollowUpStatus,
)
from app.services.enquiry_service import apply_sop_match, auto_escalate_no_match
from app.services.sop_matcher import match_sop, render_response

configure_logging()
logger = get_logger(__name__)


@celery.task(
    name="closira.process_enquiry",
    bind=True,
    max_retries=3,
    default_retry_delay=10,
)
def process_enquiry(self, enquiry_id: str) -> dict:
    """Async pipeline step that runs immediately after an enquiry is created.

    Steps:
      1. Look up the enquiry.
      2. Run keyword-based SOP matching on the inbound message.
      3. If matched: store SOP key/label/suggested response and mark qualified.
      4. If not matched: auto-escalate and log the event.
    """
    logger.info("task.process_enquiry.start", enquiry_id=enquiry_id, task_id=self.request.id)

    db = SessionLocal()
    try:
        enquiry = db.query(Enquiry).filter(Enquiry.id == enquiry_id).first()
        if enquiry is None:
            logger.warning("task.process_enquiry.not_found", enquiry_id=enquiry_id)
            return {"status": "not_found", "enquiry_id": enquiry_id}

        sop = match_sop(enquiry.initial_message)

        if sop is None:
            auto_escalate_no_match(db, enquiry_id)
            logger.info("task.process_enquiry.no_match_escalated", enquiry_id=enquiry_id)
            return {"status": "escalated", "enquiry_id": enquiry_id, "matched": False}

        response = render_response(sop, enquiry.customer_name)
        apply_sop_match(db, enquiry_id, sop.key, sop.label, response)
        logger.info(
            "task.process_enquiry.matched",
            enquiry_id=enquiry_id,
            sop_key=sop.key,
            sop_label=sop.label,
        )
        return {
            "status": "qualified",
            "enquiry_id": enquiry_id,
            "matched": True,
            "sop_key": sop.key,
        }
    except Exception as exc:
        logger.exception(
            "task.process_enquiry.error",
            enquiry_id=enquiry_id,
            error=str(exc),
        )
        raise self.retry(exc=exc)
    finally:
        db.close()


@celery.task(
    name="closira.send_followup",
    bind=True,
    max_retries=3,
    default_retry_delay=30,
)
def send_followup(self, follow_up_id: str) -> dict:
    """Fires when a scheduled follow-up's countdown elapses.

    Posts an outbound AI message into the conversation, marks the follow-up sent,
    and writes a status event. Idempotent on already-sent follow-ups.
    """
    logger.info("task.send_followup.start", follow_up_id=follow_up_id, task_id=self.request.id)

    db = SessionLocal()
    try:
        fup = db.query(FollowUp).filter(FollowUp.id == follow_up_id).first()
        if fup is None:
            logger.warning("task.send_followup.not_found", follow_up_id=follow_up_id)
            return {"status": "not_found", "follow_up_id": follow_up_id}

        if fup.status != FollowUpStatus.pending:
            logger.info(
                "task.send_followup.skip_non_pending",
                follow_up_id=follow_up_id,
                current_status=fup.status.value,
            )
            return {"status": "skipped", "follow_up_id": follow_up_id}

        enquiry = db.query(Enquiry).filter(Enquiry.id == fup.enquiry_id).first()
        if enquiry is None:
            logger.warning(
                "task.send_followup.enquiry_missing",
                follow_up_id=follow_up_id,
            )
            return {"status": "skipped", "follow_up_id": follow_up_id}

        template = fup.message_template or (
            "Hi {customer_name}, just following up on your enquiry — let us know if you need anything!"
        )
        content = template.format(customer_name=enquiry.customer_name)

        db.add(ConversationMessage(
            enquiry_id=enquiry.id,
            direction=MessageDirection.outbound,
            sender=MessageSender.ai,
            content=content,
        ))

        fup.status = FollowUpStatus.sent

        db.add(StatusEvent(
            enquiry_id=enquiry.id,
            event_type="follow_up_sent",
            description="Scheduled follow-up message delivered",
            meta={"follow_up_id": follow_up_id},
        ))

        db.commit()

        logger.info(
            "task.send_followup.sent",
            follow_up_id=follow_up_id,
            enquiry_id=enquiry.id,
        )
        return {"status": "sent", "follow_up_id": follow_up_id, "enquiry_id": enquiry.id}
    except Exception as exc:
        logger.exception(
            "task.send_followup.error",
            follow_up_id=follow_up_id,
            error=str(exc),
        )
        raise self.retry(exc=exc)
    finally:
        db.close()