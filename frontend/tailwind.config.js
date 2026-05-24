/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./App.{js,jsx,ts,tsx}",
    "./src/**/*.{js,jsx,ts,tsx}",
  ],
  presets: [require("nativewind/preset")],
  theme: {
    extend: {
      colors: {
        // Brand
        brand: {
          DEFAULT: "#4F46E5",
          dark: "#3730A3",
          light: "#EEF2FF",
        },
        // Channels
        whatsapp: {
          DEFAULT: "#22C55E",
          bg: "#DCFCE7",
        },
        email: {
          DEFAULT: "#3B82F6",
          bg: "#DBEAFE",
        },
        call: {
          DEFAULT: "#F59E0B",
          bg: "#FEF3C7",
        },
        // Statuses
        status: {
          new: "#3B82F6",
          newBg: "#DBEAFE",
          qualified: "#10B981",
          qualifiedBg: "#D1FAE5",
          escalated: "#EF4444",
          escalatedBg: "#FEE2E2",
        },
        // Urgency
        urgency: {
          high: "#EF4444",
          highBg: "#FEE2E2",
          medium: "#F59E0B",
          mediumBg: "#FEF3C7",
        },
        // Neutrals
        ink: {
          900: "#0F172A",
          700: "#334155",
          500: "#64748B",
          300: "#CBD5E1",
          100: "#F1F5F9",
          50: "#F8FAFC",
        },
      },
    },
  },
  plugins: [],
};