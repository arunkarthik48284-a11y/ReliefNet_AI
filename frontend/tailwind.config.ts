/** @type {import('tailwindcss').Config} */
export default {
  darkMode: ["class"],
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        canvas: "#090E1A",
        surface: "#111827",
        "surface-elevated": "#162032",
        border: "#1F2937",
        accent: {
          cyan: "#06B6D4",
          blue: "#3B82F6",
        },
        status: {
          critical: "#EF4444",
          warning: "#F59E0B",
          success: "#10B981",
        },
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
        mono: ["JetBrains Mono", "ui-monospace", "monospace"],
      },
    },
  },
  plugins: [],
};
