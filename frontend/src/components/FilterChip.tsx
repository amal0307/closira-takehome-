import { Text, TouchableOpacity } from "react-native";

interface FilterChipProps {
    label: string;
    active: boolean;
    onPress: () => void;
    count?: number;
}

export function FilterChip({ label, active, onPress, count }: FilterChipProps) {
    return (
        <TouchableOpacity
            onPress={onPress}
            activeOpacity={0.7}
            className={`flex-row items-center gap-1.5 rounded-full px-3 py-1.5 border ${active
                ? "bg-brand border-brand"
                : "bg-white border-ink-300"
                }`}
        >
            <Text
                className={`text-sm font-medium ${active ? "text-white" : "text-ink-700"
                    }`}
            >
                {label}
            </Text>
            {count !== undefined ? (
                <Text
                    className={`text-xs font-semibold ${active ? "text-white opacity-80" : "text-ink-500"
                        }`}
                >
                    {count}
                </Text>
            ) : null}
        </TouchableOpacity>
    );
}