import { ScrollView, Text, View } from "react-native";
import { Ionicons } from "@expo/vector-icons";

import { Card } from "../components/Card";
import { ChannelBadge } from "../components/ChannelBadge";
import { StatusPill } from "../components/StatusPill";
import { MessageBubble } from "../components/MessageBubble";
import { TimelineItem } from "../components/TimelineItem";
import { EmptyState } from "../components/EmptyState";
import { getEnquiryById } from "../utils/data";
import { timeAgo } from "../utils/format";
import type { RootStackScreenProps } from "../navigation/types";

export function ConversationDetailScreen({
    route,
}: RootStackScreenProps<"ConversationDetail">) {
    const enquiry = getEnquiryById(route.params.enquiryId);

    if (!enquiry) {
        return (
            <View className="flex-1 bg-ink-50">
                <EmptyState
                    icon="alert-circle-outline"
                    title="Enquiry not found"
                    description={`No enquiry with id ${route.params.enquiryId}`}
                />
            </View>
        );
    }

    return (
        <ScrollView
            className="flex-1 bg-ink-50"
            contentContainerStyle={{ padding: 20, paddingBottom: 32 }}
            showsVerticalScrollIndicator={false}
        >
            {/* Customer info card */}
            <Card className="mb-4">
                <View className="flex-row items-start justify-between mb-3">
                    <View className="flex-1 mr-2">
                        <Text className="text-xl font-bold text-ink-900">
                            {enquiry.customer_name}
                        </Text>
                        <Text className="text-xs text-ink-500 mt-1">
                            Received {timeAgo(enquiry.created_at)}
                        </Text>
                    </View>
                    <StatusPill status={enquiry.status} />
                </View>
                <ChannelBadge channel={enquiry.channel} size="sm" />
            </Card>

            {/* SOP match banner */}
            {enquiry.matched_sop_label ? (
                <View className="rounded-2xl bg-brand-light border border-brand p-4 mb-4">
                    <View className="flex-row items-center gap-2 mb-1">
                        <Ionicons name="checkmark-circle" size={16} color="#4F46E5" />
                        <Text className="text-xs font-semibold text-brand uppercase tracking-wide">
                            SOP Match
                        </Text>
                    </View>
                    <Text className="text-base font-semibold text-ink-900">
                        {enquiry.matched_sop_label}
                    </Text>
                    {enquiry.matched_sop_key ? (
                        <Text className="text-xs text-ink-500 mt-0.5">
                            Key: {enquiry.matched_sop_key}
                        </Text>
                    ) : null}
                </View>
            ) : null}

            {/* AI suggested response */}
            {enquiry.suggested_response ? (
                <Card className="mb-4">
                    <View className="flex-row items-center gap-2 mb-2">
                        <Ionicons name="sparkles" size={16} color="#4F46E5" />
                        <Text className="text-xs font-semibold text-brand uppercase tracking-wide">
                            AI Summary
                        </Text>
                    </View>
                    <Text className="text-sm text-ink-700 italic">
                        {enquiry.suggested_response}
                    </Text>
                </Card>
            ) : null}

            {/* Escalation banner */}
            {enquiry.escalation_reason ? (
                <View className="rounded-2xl bg-status-escalatedBg border border-status-escalated p-4 mb-4">
                    <View className="flex-row items-center gap-2 mb-1">
                        <Ionicons name="flag" size={16} color="#EF4444" />
                        <Text className="text-xs font-semibold text-status-escalated uppercase tracking-wide">
                            Escalated
                        </Text>
                    </View>
                    <Text className="text-sm text-ink-700">
                        {enquiry.escalation_reason}
                    </Text>
                </View>
            ) : null}

            {/* Conversation thread */}
            <Text className="text-sm font-semibold text-ink-700 mb-3 uppercase tracking-wide">
                Conversation
            </Text>
            <View className="mb-6">
                {enquiry.messages.length === 0 ? (
                    <Text className="text-sm text-ink-500 italic">No messages yet.</Text>
                ) : (
                    enquiry.messages.map((msg) => (
                        <MessageBubble key={msg.id} message={msg} />
                    ))
                )}
            </View>

            {/* Status timeline */}
            <Text className="text-sm font-semibold text-ink-700 mb-3 uppercase tracking-wide">
                Status Timeline
            </Text>
            <Card>
                {enquiry.events.map((evt, idx) => (
                    <TimelineItem
                        key={evt.id}
                        event={evt}
                        isLast={idx === enquiry.events.length - 1}
                    />
                ))}
            </Card>
        </ScrollView>
    );
}