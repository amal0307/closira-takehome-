import { Text, View } from "react-native";

interface ScreenHeaderProps {
    title: string;
    subtitle?: string;
}

export function ScreenHeader({ title, subtitle }: ScreenHeaderProps) {
    return (
        <View className="px-5 pt-2 pb-4">
            <Text className="text-2xl font-bold text-ink-900">{title}</Text>
            {subtitle ? (
                <Text className="text-sm text-ink-500 mt-1">{subtitle}</Text>
            ) : null}
        </View>
    );
}