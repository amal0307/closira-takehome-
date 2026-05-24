import { Text, View } from "react-native";
import { Ionicons } from "@expo/vector-icons";
import type { Urgency } from "../types/api";

const CONFIG: Record<
    Urgency,
    { label: string; bg: string; fg: string; iconColor: string }
> = {
    high: {
        label: "High",
        bg: "bg-urgency-highBg",
        fg: "text-urgency-high",
        iconColor: "#EF4444",
    },
    medium: {
        label: "Medium",
        bg: "bg-urgency-mediumBg",
        fg: "text-urgency-medium",
        iconColor: "#F59E0B",
    },
    low: { label: "Low", bg: "bg-ink-100", fg: "text-ink-500", iconColor: "#64748B" },
};

interface UrgencyPillProps {
    urgency: Urgency;
}

export function UrgencyPill({ urgency }: UrgencyPillProps) {
    const cfg = CONFIG[urgency];
    return (
        <View className={`flex-row items-center gap-1 rounded-full px-2 py-0.5 ${cfg.bg}`}>
            <Ionicons name="alert-circle" size={12} color={cfg.iconColor} />
            <Text className={`text-xs font-semibold ${cfg.fg}`}>{cfg.label}</Text>
        </View>
    );
}