// Small helpers for relative time, channel labels, etc. Used across screens.

export function timeAgo(iso: string): string {
    const then = new Date(iso).getTime();
    const now = Date.now();
    const diffSec = Math.floor((now - then) / 1000);

    if (diffSec < 60) return "just now";
    if (diffSec < 3600) return `${Math.floor(diffSec / 60)}m ago`;
    if (diffSec < 86400) return `${Math.floor(diffSec / 3600)}h ago`;
    if (diffSec < 604800) return `${Math.floor(diffSec / 86400)}d ago`;
    return new Date(iso).toLocaleDateString();
}

export function timeUntil(iso: string): string {
    const then = new Date(iso).getTime();
    const now = Date.now();
    const diffSec = Math.floor((then - now) / 1000);

    if (diffSec < 0) return "overdue";
    if (diffSec < 60) return "in <1m";
    if (diffSec < 3600) return `in ${Math.floor(diffSec / 60)}m`;
    if (diffSec < 86400) return `in ${Math.floor(diffSec / 3600)}h`;
    return `in ${Math.floor(diffSec / 86400)}d`;
}

export function formatTime(iso: string): string {
    return new Date(iso).toLocaleTimeString([], {
        hour: "2-digit",
        minute: "2-digit",
    });
}

export function channelLabel(channel: "whatsapp" | "email" | "call"): string {
    return { whatsapp: "WhatsApp", email: "Email", call: "Call" }[channel];
}

export function statusLabel(
    status: "new" | "processing" | "qualified" | "escalated" | "resolved"
): string {
    return status.charAt(0).toUpperCase() + status.slice(1);
}