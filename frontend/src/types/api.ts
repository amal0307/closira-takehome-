// Mirrors backend/app/schemas/enquiry.py and backend/app/models/enquiry.py
// If the backend contract changes, change these types and the mock data together.

export type Channel = "whatsapp" | "email" | "call";

export type Status = "new" | "processing" | "qualified" | "escalated" | "resolved";

export type MessageDirection = "inbound" | "outbound";

export type MessageSender = "customer" | "ai" | "agent";

export type FollowUpStatus = "pending" | "sent" | "cancelled";

export type Urgency = "high" | "medium" | "low";

export interface ConversationMessage {
    id: string;
    direction: MessageDirection;
    sender: MessageSender;
    content: string;
    created_at: string;
}

export interface StatusEvent {
    id: string;
    event_type: string;
    description: string;
    meta?: Record<string, unknown> | null;
    created_at: string;
}

export interface FollowUp {
    id: string;
    enquiry_id: string;
    scheduled_for: string;
    message_template: string | null;
    status: FollowUpStatus;
    created_at: string;
    customer_name?: string;
    channel?: Channel;
}

export interface Enquiry {
    id: string;
    tenant_id: string;
    customer_name: string;
    channel: Channel;
    status: Status;
    initial_message: string;
    matched_sop_key: string | null;
    matched_sop_label: string | null;
    suggested_response: string | null;
    escalation_reason: string | null;
    created_at: string;
    updated_at: string;
    messages: ConversationMessage[];
    events: StatusEvent[];
    follow_ups: FollowUp[];
}

// Frontend-only view types (not on the backend — derived for dashboard)
export interface EscalationView {
    id: string;
    customer_name: string;
    channel: Channel;
    reason: string;
    urgency: Urgency;
    received_at: string;
}

export interface DashboardStats {
    leads_today: number;
    missed_enquiries: number;
    open_escalations: number;
    follow_ups_due: number;
}

export interface ActivityFeedItem {
    id: string;
    enquiry_id: string;
    customer_name: string;
    channel: Channel;
    preview: string;
    status: Status;
    created_at: string;
}