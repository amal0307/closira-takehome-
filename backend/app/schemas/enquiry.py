from datetime import datetime
from typing import Any
from pydantic import BaseModel, Field, ConfigDict
from app.models.enquiry import (
    Channel,
    Status,
    MessageDirection,
    MessageSender,
    FollowUpStatus,
)


class EnquiryCreate(BaseModel):
    customer_name: str = Field(..., min_length=1, max_length=200)
    channel: Channel
    message: str = Field(..., min_length=1, description="The inbound customer message")
    tenant_id: str | None = Field(
        None, description="Optional tenant id. Defaults to DEFAULT_TENANT_ID from env."
    )

    model_config = ConfigDict(json_schema_extra={
        "example": {
            "customer_name": "Sarah Martinez",
            "channel": "whatsapp",
            "message": "Hi, I'd like to book a table for 4 this Saturday at 7pm",
            "tenant_id": "tenant_demo"
        }
    })


class EnquiryCreateResponse(BaseModel):
    id: str
    status: Status
    message: str = Field(..., description="Confirmation that the enquiry was accepted for async processing")

    model_config = ConfigDict(json_schema_extra={
        "example": {
            "id": "enq_a3f2c1b8e9d4",
            "status": "new",
            "message": "Enquiry accepted, processing in background"
        }
    })


class FollowUpCreate(BaseModel):
    delay_minutes: int = Field(
        ..., gt=0, le=10080,
        description="Minutes from now to schedule the follow-up. Max 1 week (10080)."
    )
    message_template: str | None = Field(
        None,
        description="Optional template. Supports {customer_name} as a placeholder."
    )

    model_config = ConfigDict(json_schema_extra={
        "example": {
            "delay_minutes": 60,
            "message_template": "Hi {customer_name}, just checking in on your enquiry — happy to help if you have more questions!"
        }
    })


class FollowUpResponse(BaseModel):
    id: str
    enquiry_id: str
    scheduled_for: datetime
    message_template: str | None
    status: FollowUpStatus
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class EscalateRequest(BaseModel):
    reason: str = Field(..., min_length=1, max_length=500)

    model_config = ConfigDict(json_schema_extra={
        "example": {
            "reason": "Customer explicitly requested a human manager after pricing complaint."
        }
    })


class EscalateResponse(BaseModel):
    id: str
    status: Status
    escalation_reason: str


class ConversationMessageOut(BaseModel):
    id: str
    direction: MessageDirection
    sender: MessageSender
    content: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class StatusEventOut(BaseModel):
    id: str
    event_type: str
    description: str
    meta: dict[str, Any] | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class FollowUpOut(BaseModel):
    id: str
    scheduled_for: datetime
    message_template: str | None
    status: FollowUpStatus
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class EnquiryHistory(BaseModel):
    id: str
    tenant_id: str
    customer_name: str
    channel: Channel
    status: Status
    initial_message: str
    matched_sop_key: str | None
    matched_sop_label: str | None
    suggested_response: str | None
    escalation_reason: str | None
    created_at: datetime
    updated_at: datetime
    messages: list[ConversationMessageOut]
    events: list[StatusEventOut]
    follow_ups: list[FollowUpOut]

    model_config = ConfigDict(from_attributes=True)


class HealthResponse(BaseModel):
    status: str = Field(..., description="Overall API status: 'ok' or 'degraded'")
    database: str = Field(..., description="Database connectivity: 'connected' or 'unreachable'")
    redis: str = Field(..., description="Redis connectivity: 'connected' or 'unreachable'")
    version: str

    model_config = ConfigDict(json_schema_extra={
        "example": {
            "status": "ok",
            "database": "connected",
            "redis": "connected",
            "version": "0.1.0"
        }
    })