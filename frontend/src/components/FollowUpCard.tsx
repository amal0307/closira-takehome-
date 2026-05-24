import { Text, TouchableOpacity, View } from "react-native";
import { Ionicons } from "@expo/vector-icons";
import { ChannelBadge } from "./ChannelBadge";
import { timeUntil } from "../utils/format";
import type { FollowUp } from "../types/api";

interface FollowUpCardProps {
    followUp: FollowUp;
    onPress?: () => void;
    onMarkDone?: () => void;
}

export function FollowUpCard({
    followUp,
    onPress,
    onMarkDone,
}: FollowUpCardProps) {
    const due = timeUntil(followUp.scheduled_for);
    const isOverdue = due === "overdue";
    const preview =
        followUp.message_template?.replace(
            "{customer_name}",
            followUp.customer_name ?? "customer"
        ) ?? "(no template — default message will be sent)";

    return (
        <TouchableOpacity
            onPress={onPress}
            activeOpacity={0.7}
            className="rounded-2xl bg-white border border-ink-100 p-4 mb-3"
        >
            <View className="flex-row items-start justify-between mb-2">
                <View className="flex-1 mr-2">
                    <Text className="font-semibold text-ink-900 text-base">
                        {followUp.customer_name ?? "Unknown customer"}
                    </Text>
                    <View className="flex-row items-center gap-1 mt-1">
                        <Ionicons
                            name="time-outline"
                            size={12}
                            color={isOverdue ? "#EF4444" : "#64748B"}
                        />
                        <Text
                            className={`text-xs ${isOverdue
                                ? "text-status-escalated font-semibold"
                                : "text-ink-500"
                                }`}
                        >
                            {isOverdue ? "Overdue" : `Due ${due}`}
                        </Text>
                    </View>
                </View>
                {followUp.channel ? (
                    <ChannelBadge channel={followUp.channel} size="sm" />
                ) : null}
            </View>

            <Text className="text-sm text-ink-700 mb-3" numberOfLines={2}>
                {preview}
            </Text>

            <TouchableOpacity
                onPress={(e) => {
                    e.stopPropagation?.();
                    onMarkDone?.();
                }}
                activeOpacity={0.7}
                className="self-start flex-row items-center gap-1 rounded-full bg-status-qualifiedBg px-3 py-1.5"
            >
                <Ionicons name="checkmark-circle" size={14} color="#10B981" />
                <Text className="text-xs font-semibold text-status-qualified">
                    Mark done
                </Text>
            </TouchableOpacity>
        </TouchableOpacity>
    );
}