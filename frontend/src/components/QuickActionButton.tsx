import { Text, TouchableOpacity } from "react-native";
import { Ionicons } from "@expo/vector-icons";

interface QuickActionButtonProps {
    label: string;
    icon: keyof typeof Ionicons.glyphMap;
    onPress?: () => void;
}

export function QuickActionButton({
    label,
    icon,
    onPress,
}: QuickActionButtonProps) {
    return (
        <TouchableOpacity
            onPress={onPress}
            activeOpacity={0.7}
            className="flex-1 rounded-2xl bg-brand py-3 px-3 items-center"
        >
            <Ionicons name={icon} size={20} color="#ffffff" />
            <Text className="text-xs font-semibold text-white mt-1.5 text-center">
                {label}
            </Text>
        </TouchableOpacity>
    );
}