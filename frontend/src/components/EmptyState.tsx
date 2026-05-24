import { Text, View } from "react-native";
import { Ionicons } from "@expo/vector-icons";

interface EmptyStateProps {
    icon?: keyof typeof Ionicons.glyphMap;
    title: string;
    description?: string;
}

export function EmptyState({
    icon = "file-tray-outline",
    title,
    description,
}: EmptyStateProps) {
    return (
        <View className="items-center justify-center py-12 px-6">
            <View className="h-16 w-16 rounded-full bg-ink-100 items-center justify-center mb-4">
                <Ionicons name={icon} size={32} color="#64748B" />
            </View>
            <Text className="text-base font-semibold text-ink-900 mb-1">{title}</Text>
            {description ? (
                <Text className="text-sm text-ink-500 text-center">{description}</Text>
            ) : null}
        </View>
    );
}