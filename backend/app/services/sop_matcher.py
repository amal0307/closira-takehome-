from dataclasses import dataclass


@dataclass(frozen=True)
class SOP:
    key: str
    label: str
    keywords: tuple[str, ...]
    suggested_response: str


SOPS: tuple[SOP, ...] = (
    SOP(
        key="booking_enquiry",
        label="Booking / Reservation Enquiry",
        keywords=(
            "book", "booking", "reservation", "reserve", "table",
            "appointment", "schedule", "slot", "availability",
        ),
        suggested_response=(
            "Hi {customer_name}, thanks for reaching out! "
            "I'd be happy to help with your booking. "
            "Could you confirm the date, time, and party size so I can check availability?"
        ),
    ),
    SOP(
        key="pricing_question",
        label="Pricing Question",
        keywords=(
            "price", "pricing", "cost", "quote", "how much",
            "fee", "rate", "charges", "estimate",
        ),
        suggested_response=(
            "Hi {customer_name}, happy to share pricing details! "
            "Our standard rates are on our website, "
            "and I can send a tailored quote if you let me know what you're looking for."
        ),
    ),
    SOP(
        key="complaint",
        label="Complaint / Negative Feedback",
        keywords=(
            "complaint", "complain", "unhappy", "refund", "manager",
            "terrible", "awful", "disappointed", "bad", "worst",
            "angry", "frustrated",
        ),
        suggested_response=(
            "Hi {customer_name}, I'm really sorry to hear about your experience. "
            "I've escalated this to our manager who will reach out personally within the next few hours."
        ),
    ),
    SOP(
        key="after_hours",
        label="After-Hours Message",
        keywords=(
            "open", "hours", "closing", "closed", "late",
            "still available", "what time", "when do you", "when are you",
        ),
        suggested_response=(
            "Hi {customer_name}, thanks for getting in touch! "
            "Our team typically responds between 9am and 7pm. "
            "I've logged your message and someone will reply first thing during business hours."
        ),
    ),
    SOP(
        key="support_request",
        label="Support / Technical Request",
        keywords=(
            "help", "support", "problem", "broken", "not working",
            "error", "doesn't work", "stopped working", "trouble",
        ),
        suggested_response=(
            "Hi {customer_name}, sorry you're running into an issue. "
            "Could you share a quick description of what's happening (and a screenshot if possible)? "
            "We'll get this sorted as quickly as we can."
        ),
    ),
)


def match_sop(message: str) -> SOP | None:
    """Return the best-matching SOP for an inbound message, or None if nothing matched.

    Scoring is a simple keyword-occurrence count. Highest score wins; ties go to the
    first-defined SOP. Returning None signals the worker to auto-escalate.
    """
    if not message:
        return None

    normalized = message.lower()
    best_sop: SOP | None = None
    best_score = 0

    for sop in SOPS:
        score = sum(1 for kw in sop.keywords if kw in normalized)
        if score > best_score:
            best_score = score
            best_sop = sop

    return best_sop


def render_response(sop: SOP, customer_name: str) -> str:
    return sop.suggested_response.format(customer_name=customer_name)