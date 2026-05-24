import enum
import uuid
from datetime import datetime
from sqlalchemy import String, DateTime, ForeignKey, Enum as SQLEnum, Text, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class Channel(str, enum.Enum):
    whatsapp = "whatsapp"
    email = "email"
    call = "call"


class Status(str, enum.Enum):
    new = "new"
    processing = "processing"
    qualified = "qualified"
    escalated = "escalated"
    resolved = "resolved"


class MessageDirection(str, enum.Enum):
    inbound = "inbound"
    outbound = "outbound"


class MessageSender(str, enum.Enum):
    customer = "customer"
    ai = "ai"
    agent = "agent"


class FollowUpStatus(str, enum.Enum):
    pending = "pending"
    sent = "sent"
    cancelled = "cancelled"


def _enq_id() -> str:
    return f"enq_{uuid.uuid4().hex[:12]}"


def _msg_id() -> str:
    return f"msg_{uuid.uuid4().hex[:12]}"


def _evt_id() -> str:
    return f"evt_{uuid.uuid4().hex[:12]}"


def _fup_id() -> str:
    return f"fup_{uuid.uuid4().hex[:12]}"


class Enquiry(Base):
    __tablename__ = "enquiries"

    id: Mapped[str] = mapped_column(String(40), primary_key=True, default=_enq_id)
    tenant_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    customer_name: Mapped[str] = mapped_column(String(200), nullable=False)
    channel: Mapped[Channel] = mapped_column(SQLEnum(Channel), nullable=False)
    initial_message: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[Status] = mapped_column(SQLEnum(Status), default=Status.new, nullable=False)
    matched_sop_key: Mapped[str | None] = mapped_column(String(64), nullable=True)
    matched_sop_label: Mapped[str | None] = mapped_column(String(200), nullable=True)
    suggested_response: Mapped[str | None] = mapped_column(Text, nullable=True)
    escalation_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    messages: Mapped[list["ConversationMessage"]] = relationship(
        back_populates="enquiry",
        cascade="all, delete-orphan",
        order_by="ConversationMessage.created_at",
    )
    events: Mapped[list["StatusEvent"]] = relationship(
        back_populates="enquiry",
        cascade="all, delete-orphan",
        order_by="StatusEvent.created_at",
    )
    follow_ups: Mapped[list["FollowUp"]] = relationship(
        back_populates="enquiry",
        cascade="all, delete-orphan",
        order_by="FollowUp.scheduled_for",
    )


class ConversationMessage(Base):
    __tablename__ = "conversation_messages"

    id: Mapped[str] = mapped_column(String(40), primary_key=True, default=_msg_id)
    enquiry_id: Mapped[str] = mapped_column(
        String(40), ForeignKey("enquiries.id", ondelete="CASCADE"), nullable=False, index=True
    )
    direction: Mapped[MessageDirection] = mapped_column(SQLEnum(MessageDirection), nullable=False)
    sender: Mapped[MessageSender] = mapped_column(SQLEnum(MessageSender), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.utcnow, nullable=False
    )

    enquiry: Mapped["Enquiry"] = relationship(back_populates="messages")


class StatusEvent(Base):
    __tablename__ = "status_events"

    id: Mapped[str] = mapped_column(String(40), primary_key=True, default=_evt_id)
    enquiry_id: Mapped[str] = mapped_column(
        String(40), ForeignKey("enquiries.id", ondelete="CASCADE"), nullable=False, index=True
    )
    event_type: Mapped[str] = mapped_column(String(64), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    meta: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.utcnow, nullable=False
    )

    enquiry: Mapped["Enquiry"] = relationship(back_populates="events")


class FollowUp(Base):
    __tablename__ = "follow_ups"

    id: Mapped[str] = mapped_column(String(40), primary_key=True, default=_fup_id)
    enquiry_id: Mapped[str] = mapped_column(
        String(40), ForeignKey("enquiries.id", ondelete="CASCADE"), nullable=False, index=True
    )
    scheduled_for: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    message_template: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[FollowUpStatus] = mapped_column(
        SQLEnum(FollowUpStatus), default=FollowUpStatus.pending, nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.utcnow, nullable=False
    )

    enquiry: Mapped["Enquiry"] = relationship(back_populates="follow_ups")