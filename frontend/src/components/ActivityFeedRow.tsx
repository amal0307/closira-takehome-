import { Text, TouchableOpacity, View } from "react-native";
import { ChannelBadge } from "./ChannelBadge";
import { StatusPill } from "./StatusPill";
import { timeAgo } from "../utils/format";
import type { ActivityFeedItem } from "../types/api";

interface ActivityFeedRowProps {
    item: ActivityFeedItem;
    onPress?: () => void;
}

export function ActivityFeedRow({ item, onPress }: ActivityFeedRowProps) {
    return (
        <TouchableOpacity
            onPress={onPress}
            activeOpacity={0.7}
            className="py-3 border-b border-ink-100"
        >
            <View className="flex-row items-center justify-between mb-1">
                <Text className="font-semibold text-ink-900">{item.customer_name}</Text>
                <Text className="text-xs text-ink-500">{timeAgo(item.created_at)}</Text>
            </View>
            <Text className="text-sm text-ink-700 mb-2" numberOfLines={2}>
                {item.preview}
            </Text>
            <View className="flex-row items-center gap-2">
                <ChannelBadge channel={item.channel} size="sm" />
                <StatusPill status={item.status} />
            </View>
        </TouchableOpacity>
    );
}