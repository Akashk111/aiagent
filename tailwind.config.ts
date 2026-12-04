import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: "class",
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        // Stitch AetherOps Midnight Purple tokens
        primary: "#8B5CF6",
        "on-primary": "#090B16",
        "primary-container": "#2D1E5F",
        "on-primary-container": "#EDE9FE",
        secondary: "#00D4FF",
        "on-secondary": "#041E28",
        "secondary-container": "#093042",
        "on-secondary-container": "#B8F2FF",
        tertiary: "#6366F1",
        "on-tertiary": "#070708",
        "tertiary-container": "#252866",
        "on-tertiary-container": "#E0E7FF",
        surface: "#090B16",
        "surface-container-low": "#111426",
        "surface-container": "#17152B",
        "surface-container-high": "#1F1D38",
        "surface-container-highest": "#29264A",
        "on-surface": "#F8FAFC",
        "on-surface-variant": "#A1A1AA",
        outline: "#4B476B",
        "outline-variant": "#2C294A",
        success: "#10B981",
        "on-success": "#002114",
        "success-container": "#064E3B",
        "on-success-container": "#A7F3D0",
        warning: "#F59E0B",
        "on-warning": "#271900",
        "warning-container": "#451A03",
        "on-warning-container": "#FDE68A",
        error: "#EF4444",
        "on-error": "#410002",
        "error-container": "#690005",
        "on-error-container": "#FFDAD6",

        // Legacy aliases preserved for compatibility
        background: "#090B16",
        "brand-blue": "#3987FF",
        "brand-cyan": "#00D4FF",
        "brand-purple": "#8B5CF6",
      },
      fontFamily: {
        display: ["var(--font-display)", "system-ui", "sans-serif"],
        headline: ["var(--font-display)", "system-ui", "sans-serif"],
        title: ["var(--font-body)", "system-ui", "sans-serif"],
        body: ["var(--font-body)", "system-ui", "sans-serif"],
        label: ["var(--font-body)", "system-ui", "sans-serif"],
        mono: ["var(--font-mono)", "ui-monospace", "monospace"],
      },
      spacing: {
        "gutter-xs": "4px",
        "gutter-sm": "8px",
        "gutter-md": "16px",
        "gutter-lg": "24px",
        "gutter-xl": "32px",
      },
      boxShadow: {
        "glow-blue": "0 0 24px -6px rgba(99, 102, 241, 0.35)",
        "glow-purple": "0 0 24px -6px rgba(139, 92, 246, 0.38)",
        "glow-cyan": "0 0 24px -6px rgba(0, 212, 255, 0.32)",
      },
    },
  },
  plugins: [],
};
export default config;
