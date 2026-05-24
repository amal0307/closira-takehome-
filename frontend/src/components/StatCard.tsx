import { Text, View } from "react-native";
import { Ionicons } from "@expo/vector-icons";

interface StatCardProps {
    label: string;
    value: number | string;
    icon: keyof typeof Ionicons.glyphMap;
    accent?: "brand" | "warning" | "danger" | "success";
}

const ACCENTS = {
    brand: { iconBg: "bg-brand-light", iconColor: "#4F46E5" },
    warning: { iconBg: "bg-call-bg", iconColor: "#F59E0B" },
    danger: { iconBg: "bg-status-escalatedBg", iconColor: "#EF4444" },
    success: { iconBg: "bg-status-qualifiedBg", iconColor: "#10B981" },
};

export function StatCard({
    label,
    value,
    icon,
    accent = "brand",
}: StatCardProps) {
    const a = ACCENTS[accent];
    return (
        <View className="flex-1 rounded-2xl bg-white border border-ink-100 p-4">
            <View
                className={`h-9 w-9 rounded-full items-center justify-center mb-3 ${a.iconBg}`}
            >
                <Ionicons name={icon} size={18} color={a.iconColor} />
            </View>
            <Text className="text-2xl font-bold text-ink-900">{value}</Text>
            <Text className="text-xs text-ink-500 mt-0.5">{label}</Text>
        </View>
    );
}