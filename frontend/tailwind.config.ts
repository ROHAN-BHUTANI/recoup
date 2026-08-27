/**
 * Design tokens extracted directly from the Stitch source's inline Tailwind
 * CDN config (ui.razorpay.txt, lines ~12-106) -- values are copied, not
 * reinvented, so the resulting UI matches the approved visual direction.
 * Colors here are the Material-3-style token names Stitch generated; only
 * the ones actually used across the four screens were kept.
 */
import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: "class",
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        primary: "#ffffff",
        "primary-fixed": "#c3f400", // the lime accent
        "primary-fixed-dim": "#abd600",
        "on-primary-fixed": "#161e00",
        "on-primary-fixed-variant": "#3c4d00",
        surface: "#131314",
        "surface-bright": "#3a393a",
        "surface-dim": "#131314",
        "surface-container-lowest": "#0e0e0f",
        "surface-container-low": "#1c1b1c",
        "surface-container": "#201f20",
        "surface-container-high": "#2a2a2b",
        "surface-container-highest": "#353436",
        "surface-variant": "#353436",
        "surface-tint": "#abd600",
        background: "#131314",
        "on-background": "#e5e2e3",
        "on-surface": "#e5e2e3",
        "on-surface-variant": "#c4c9ac",
        outline: "#8e9379",
        "outline-variant": "#444933",
        error: "#ffb4ab",
        "error-container": "#93000a",
        "on-error": "#690005",
        "on-error-container": "#ffdad6",
        secondary: "#ffdb9d",
        "secondary-container": "#feb700",
        "on-secondary": "#412d00",
        "on-secondary-container": "#6b4b00",
        tertiary: "#ffffff",
        "tertiary-container": "#d6e3ff",
        "on-tertiary-container": "#0063c3",
      },
      borderRadius: {
        DEFAULT: "0.25rem",
        lg: "0.5rem",
        xl: "0.75rem",
        full: "9999px",
      },
      spacing: {
        "card-padding": "24px",
        "stack-sm": "8px",
        gutter: "24px",
        "stack-md": "16px",
        "container-margin": "32px",
        "stack-lg": "32px",
      },
      fontFamily: {
        "data-md": ["JetBrains Mono", "monospace"],
        "data-lg": ["JetBrains Mono", "monospace"],
        "body-lg": ["Inter", "sans-serif"],
        "body-md": ["Inter", "sans-serif"],
        "body-sm": ["Inter", "sans-serif"],
        "label-caps": ["Inter", "sans-serif"],
        "headline-md": ["Geist", "Inter", "sans-serif"],
        "headline-lg": ["Geist", "Inter", "sans-serif"],
        "display-lg": ["Geist", "Inter", "sans-serif"],
      },
      fontSize: {
        "data-md": ["14px", { lineHeight: "20px", fontWeight: "500" }],
        "data-lg": ["20px", { lineHeight: "24px", letterSpacing: "-0.02em", fontWeight: "500" }],
        "body-lg": ["18px", { lineHeight: "28px", fontWeight: "400" }],
        "body-md": ["16px", { lineHeight: "24px", fontWeight: "400" }],
        "body-sm": ["14px", { lineHeight: "20px", fontWeight: "400" }],
        "label-caps": ["12px", { lineHeight: "16px", letterSpacing: "0.05em", fontWeight: "600" }],
        "headline-md": ["24px", { lineHeight: "32px", fontWeight: "600" }],
        "headline-lg": ["32px", { lineHeight: "40px", letterSpacing: "-0.01em", fontWeight: "600" }],
        "display-lg": ["48px", { lineHeight: "56px", letterSpacing: "-0.02em", fontWeight: "700" }],
      },
    },
  },
  plugins: [],
};

export default config;
