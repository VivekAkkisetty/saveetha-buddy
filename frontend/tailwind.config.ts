import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: "class",
  content: ["./src/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: {
    extend: {
      colors: {
        "brand-royal": "#1D4ED8",
        "brand-teal": "#0F766E",
        "brand-amber": "#D97707",
        "light-primary": "#0037B0",
        "light-primary-container": "#1D4ED8",
        "light-secondary": "#006A63",
        "light-secondary-container": "#99EFE5",
        "light-on-secondary-container": "#003733",
        "light-tertiary": "#6B3700",
        "light-tertiary-container": "#FFEDE3",
        "light-on-tertiary-container": "#4D2600",
        "light-surface": "#F8F9FF",
        "light-on-surface": "#0B1C30",
        "light-on-surface-variant": "#434655",
        "light-surface-container-low": "#EFF4FF",
        "light-surface-container": "#E5EEFF",
        "light-outline-variant": "#C4C5D7",
        "dark-surface": "#031427",
        "dark-surface-container": "#0A1E35",
        "dark-surface-container-low": "#07182B",
        "dark-primary": "#B7C4FF",
        "dark-primary-container": "#1D4ED8",
        "dark-secondary": "#80D5CB",
      },
      fontFamily: {
        display: ["var(--font-afacad-flux)", "sans-serif"],
        sans: [
          "var(--font-instrument-sans)",
          "var(--font-noto-tamil)",
          "var(--font-noto-telugu)",
          "var(--font-noto-devanagari)",
          "system-ui",
          "sans-serif",
        ],
        mono: ["var(--font-source-code-pro)", "monospace"],
      },
    },
  },
  plugins: [],
};

export default config;
