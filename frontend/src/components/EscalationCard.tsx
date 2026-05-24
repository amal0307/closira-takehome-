import { Text, TouchableOpacity, View } from "react-native";
import { Ionicons } from "@expo/vector-icons";
import { ChannelBadge } from "./ChannelBadge";
import { UrgencyPill } from "./UrgencyPill";
import { timeAgo } from "../utils/format";
import type { EscalationView } from "../types/api";

interface EscalationCardProps {
    escalation: EscalationView;
    onPress?: () => void;
    onResolve?: () => void;
}

export function EscalationCard({
    escalation,
    onPress,
    onResolve,
}: EscalationCardProps) {
    return (
        <TouchableOpacity
            onPress={onPress}
            activeOpacity={0.7}
            className="rounded-2xl bg-white border border-ink-100 p-4 mb-3"
        >
            <View className="flex-row items-start justify-between mb-2">
                <View className="flex-1 mr-2">
                    <Text className="font-semibold text-ink-900 text-base">
                        {escalation.customer_name}
                    </Text>
                    <Text className="text-xs text-ink-500 mt-0.5">
                        {timeAgo(escalation.received_at)}
                    </Text>
                </View>
                <UrgencyPill urgency={escalation.urgency} />
            </View>

            <Text className="text-sm text-ink-700 mb-3" numberOfLines={3}>
                {escalation.reason}
            </Text>

            <View className="flex-row items-center justify-between">
                <ChannelBadge channel={escalation.channel} size="sm" />
                <TouchableOpacity
                    onPress={(e) => {
                        e.stopPropagation?.();
                        onResolve?.();
                    }}
                    activeOpacity={0.7}
                    className="flex-row items-center gap-1 rounded-full bg-status-qualifiedBg px-3 py-1.5"
                >
                    <Ionicons name="checkmark-circle" size={14} color="#10B981" />
                    <Text className="text-xs font-semibold text-status-qualified">
                        Resolve
                    </Text>
                </TouchableOpacity>
            </View>
        </TouchableOpacity>
    );
}