import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        canvas: "#12151A",
        surface: "#1B1F26",
        "surface-raised": "#232830",
        border: { hairline: "#2C323C", strong: "#3A414D" },
        text: { primary: "#F4F5F7", secondary: "#9AA3B2", muted: "#626A78" },
        accent: { copper: "#C2793A", "copper-hover": "#D8894A", steel: "#4FA3D1" },
        status: { done: "#52C97A", partial: "#E0B23D", skipped: "#E2574C", pending: "#3A414D", replaced: "#8B7FD6" },
        intensity: { low: "#4FA3D1", moderate: "#C2793A", high: "#E2574C" },
      },
      fontFamily: {
        display: ["var(--font-display)", "sans-serif"],
        body: ["var(--font-body)", "sans-serif"],
        mono: ["var(--font-mono)", "monospace"],
      },
      borderRadius: { sm: "6px", md: "10px", lg: "12px" },
    },
  },
  plugins: [],
};
export default config;
