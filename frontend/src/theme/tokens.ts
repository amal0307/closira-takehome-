// Centralized color tokens. Mirrors the Tailwind palette so we can reference
// these from places where Tailwind classes aren't ergonomic (icons, charts, etc.).

export const colors = {
    brand: "#4F46E5",
    brandDark: "#3730A3",
    brandLight: "#EEF2FF",

    whatsapp: "#22C55E",
    whatsappBg: "#DCFCE7",
    email: "#3B82F6",
    emailBg: "#DBEAFE",
    call: "#F59E0B",
    callBg: "#FEF3C7",

    statusNew: "#3B82F6",
    statusNewBg: "#DBEAFE",
    statusQualified: "#10B981",
    statusQualifiedBg: "#D1FAE5",
    statusEscalated: "#EF4444",
    statusEscalatedBg: "#FEE2E2",

    urgencyHigh: "#EF4444",
    urgencyHighBg: "#FEE2E2",
    urgencyMedium: "#F59E0B",
    urgencyMediumBg: "#FEF3C7",

    ink900: "#0F172A",
    ink700: "#334155",
    ink500: "#64748B",
    ink300: "#CBD5E1",
    ink100: "#F1F5F9",
    ink50: "#F8FAFC",
} as const;

export type ColorToken = keyof typeof colors;