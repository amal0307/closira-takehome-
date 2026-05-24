import { Text, View } from "react-native";
import { Ionicons } from "@expo/vector-icons";
import type { Channel } from "../types/api";

const CONFIG: Record<
    Channel,
    { label: string; bg: string; fg: string; icon: keyof typeof Ionicons.glyphMap }
> = {
    whatsapp: {
        label: "WhatsApp",
        bg: "bg-whatsapp-bg",
        fg: "text-whatsapp",
        icon: "logo-whatsapp",
    },
    email: {
        label: "Email",
        bg: "bg-email-bg",
        fg: "text-email",
        icon: "mail-outline",
    },
    call: {
        label: "Call",
        bg: "bg-call-bg",
        fg: "text-call",
        icon: "call-outline",
    },
};

const ICON_COLOR: Record<Channel, string> = {
    whatsapp: "#22C55E",
    email: "#3B82F6",
    call: "#F59E0B",
};

interface ChannelBadgeProps {
    channel: Channel;
    size?: "sm" | "md";
}

export function ChannelBadge({ channel, size = "md" }: ChannelBadgeProps) {
    const cfg = CONFIG[channel];
    const padding = size === "sm" ? "px-2 py-0.5" : "px-2.5 py-1";
    const textSize = size === "sm" ? "text-xs" : "text-sm";
    const iconSize = size === "sm" ? 12 : 14;

    return (
        <View
            className={`flex-row items-center gap-1 rounded-full ${cfg.bg} ${padding}`}
        >
            <Ionicons name={cfg.icon} size={iconSize} color={ICON_COLOR[channel]} />
            <Text className={`font-medium ${cfg.fg} ${textSize}`}>{cfg.label}</Text>
        </View>
    );
}