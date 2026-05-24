import { Text, View } from "react-native";
import { formatTime } from "../utils/format";
import type { ConversationMessage } from "../types/api";

interface MessageBubbleProps {
    message: ConversationMessage;
}

const SENDER_LABEL: Record<string, string> = {
    customer: "Customer",
    ai: "AI Assistant",
    agent: "Agent",
};

export function MessageBubble({ message }: MessageBubbleProps) {
    const isOutbound = message.direction === "outbound";

    return (
        <View className={`mb-3 ${isOutbound ? "items-end" : "items-start"}`}>
            <Text className="text-xs text-ink-500 mb-1 px-1">
                {SENDER_LABEL[message.sender]} • {formatTime(message.created_at)}
            </Text>
            <View
                className={`max-w-[85%] rounded-2xl px-4 py-3 ${isOutbound
                    ? "bg-brand rounded-tr-sm"
                    : "bg-white border border-ink-100 rounded-tl-sm"
                    }`}
            >
                <Text className={isOutbound ? "text-white" : "text-ink-900"}>
                    {message.content}
                </Text>
            </View>
        </View>
    );
}