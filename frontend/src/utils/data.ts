import enquiriesJson from "../../mock/enquiries.json";
import dashboardJson from "../../mock/dashboard.json";
import escalationsJson from "../../mock/escalations.json";
import type {
    Enquiry,
    EscalationView,
    DashboardStats,
    FollowUp,
    ActivityFeedItem,
} from "../types/api";

export function getEnquiries(): Enquiry[] {
    return enquiriesJson as Enquiry[];
}

export function getEnquiryById(id: string): Enquiry | undefined {
    return (enquiriesJson as Enquiry[]).find((e) => e.id === id);
}

export function getDashboardStats(): DashboardStats {
    return dashboardJson.stats as DashboardStats;
}

export function getEscalations(): EscalationView[] {
    return escalationsJson as EscalationView[];
}

export function getPendingFollowUps(): FollowUp[] {
    const list: FollowUp[] = [];
    for (const enq of enquiriesJson as Enquiry[]) {
        for (const fup of enq.follow_ups) {
            if (fup.status === "pending") {
                list.push({
                    ...fup,
                    customer_name: enq.customer_name,
                    channel: enq.channel,
                });
            }
        }
    }
    return list.sort(
        (a, b) =>
            new Date(a.scheduled_for).getTime() -
            new Date(b.scheduled_for).getTime()
    );
}

export function getRecentActivity(limit = 6): ActivityFeedItem[] {
    return (enquiriesJson as Enquiry[])
        .slice()
        .sort(
            (a, b) =>
                new Date(b.updated_at).getTime() - new Date(a.updated_at).getTime()
        )
        .slice(0, limit)
        .map((e) => ({
            id: `act_${e.id}`,
            enquiry_id: e.id,
            customer_name: e.customer_name,
            channel: e.channel,
            preview: e.initial_message.slice(0, 80),
            status: e.status,
            created_at: e.updated_at,
        }));
}