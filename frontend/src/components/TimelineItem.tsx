import { Text, View } from "react-native";
import { Ionicons } from "@expo/vector-icons";
import { formatTime, timeAgo } from "../utils/format";
import type { StatusEvent } from "../types/api";

const EVENT_CONFIG: Record<
    string,
    { icon: keyof typeof Ionicons.glyphMap; color: string }
> = {
    created: { icon: "add-circle", color: "#3B82F6" },
    sop_matched: { icon: "checkmark-circle", color: "#10B981" },
    escalated: { icon: "flag", color: "#EF4444" },
    follow_up_scheduled: { icon: "time", color: "#F59E0B" },
    follow_up_sent: { icon: "paper-plane", color: "#10B981" },
};

const FALLBACK = { icon: "ellipse" as keyof typeof Ionicons.glyphMap, color: "#64748B" };

interface TimelineItemProps {
    event: StatusEvent;
    isLast?: boolean;
}

export function TimelineItem({ event, isLast }: TimelineItemProps) {
    const cfg = EVENT_CONFIG[event.event_type] ?? FALLBACK;
    return (
        <View className="flex-row">
            <View className="items-center mr-3">
                <View
                    className="h-8 w-8 rounded-full items-center justify-center"
                    style={{ backgroundColor: `${cfg.color}22` }}
                >
                    <Ionicons name={cfg.icon} size={16} color={cfg.color} />
                </View>
                {!isLast ? <View className="w-0.5 flex-1 bg-ink-100 my-1" /> : null}
            </View>
            <View className="flex-1 pb-4">
                <Text className="text-sm font-medium text-ink-900">{event.description}</Text>
                <Text className="text-xs text-ink-500 mt-0.5">
                    {formatTime(event.created_at)} • {timeAgo(event.created_at)}
                </Text>
            </View>
        </View>
    );
}