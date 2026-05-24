import { Text, TouchableOpacity, View } from "react-native";
import { ChannelBadge } from "./ChannelBadge";
import { StatusPill } from "./StatusPill";
import { timeAgo } from "../utils/format";
import type { Enquiry } from "../types/api";

interface LeadCardProps {
    enquiry: Enquiry;
    onPress?: () => void;
}

export function LeadCard({ enquiry, onPress }: LeadCardProps) {
    return (
        <TouchableOpacity
            onPress={onPress}
            activeOpacity={0.7}
            className="rounded-2xl bg-white border border-ink-100 p-4 mb-3"
        >
            <View className="flex-row items-start justify-between mb-2">
                <View className="flex-1 mr-2">
                    <Text className="font-semibold text-ink-900 text-base">
                        {enquiry.customer_name}
                    </Text>
                    <Text className="text-xs text-ink-500 mt-0.5">
                        {timeAgo(enquiry.created_at)}
                    </Text>
                </View>
                <StatusPill status={enquiry.status} />
            </View>

            <Text className="text-sm text-ink-700 mb-3" numberOfLines={2}>
                {enquiry.initial_message}
            </Text>

            <View className="flex-row items-center gap-2">
                <ChannelBadge channel={enquiry.channel} size="sm" />
                {enquiry.matched_sop_label ? (
                    <Text className="text-xs text-ink-500" numberOfLines={1}>
                        • {enquiry.matched_sop_label}
                    </Text>
                ) : null}
            </View>
        </TouchableOpacity>
    );
}