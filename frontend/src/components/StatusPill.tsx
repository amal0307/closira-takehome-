import { Text, View } from "react-native";
import type { Status } from "../types/api";

const CONFIG: Record<Status, { label: string; bg: string; fg: string }> = {
    new: { label: "New", bg: "bg-status-newBg", fg: "text-status-new" },
    processing: { label: "Processing", bg: "bg-ink-100", fg: "text-ink-700" },
    qualified: {
        label: "Qualified",
        bg: "bg-status-qualifiedBg",
        fg: "text-status-qualified",
    },
    escalated: {
        label: "Escalated",
        bg: "bg-status-escalatedBg",
        fg: "text-status-escalated",
    },
    resolved: { label: "Resolved", bg: "bg-ink-100", fg: "text-ink-500" },
};

interface StatusPillProps {
    status: Status;
}

export function StatusPill({ status }: StatusPillProps) {
    const cfg = CONFIG[status];
    return (
        <View className={`rounded-full px-2 py-0.5 ${cfg.bg}`}>
            <Text className={`text-xs font-semibold ${cfg.fg}`}>{cfg.label}</Text>
        </View>
    );
}