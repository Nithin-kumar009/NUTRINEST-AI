import { type Config } from "tailwindcss";

export default {
  darkMode: ["class"],
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        // Nature-inspired green palette
        primary: {
          50: "#f0fdf4",
          100: "#dcfce7",
          200: "#86efac",
          300: "#22c55e",
          400: "#16a34a",
          500: "#15803d",
          600: "#166534",
          700: "#14532d",
          800: "#164e2a",
          900: "#14532d",
        },
        herb: {
          50: "#f5f5f5",
          100: "#e5e5e5",
          200: "#d4d4d4",
          300: "#a3a3a3",
          400: "#737373",
          500: "#525252",
          600: "#404040",
          700: "#333333",
          800: "#292929",
          900: "#1f1f1f",
        },
        success: {
          50: "#f0fdf4",
          100: "#dcfce7",
          200: "#86efac",
          300: "#22c55e",
          400: "#16a34a",
          500: "#15803d",
          600: "#166534",
          700: "#14532d",
          800: "#164e2a",
          900: "#14532d",
        },
        warning: {
          50: "#fffbeb",
          100: "#fef3c7",
          200: "#fed68a",
          300: "#fdb58b",
          400: "#fbbf24",
          500: "#f59e0b",
          600: "#d97706",
          700: "#b45f0b",
          800: "#92400e",
          900: "#78350f",
        },
        danger: {
          50: "#fef2f2",
          100: "#fee2e2",
          200: "#fecaca",
          300: "#fca5a5",
          400: "#f87171",
          500: "#ef4444",
          600: "#dc2626",
          700: "#b91c1c",
          800: "#991b1b",
          900: "#7f1d1d",
        },
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
        serif: ["Georgia", "serif"],
      },
      animation: {
        "fade-in": "fadeIn 0.3s ease-in-out forwards",
        "slide-in": "slideIn 0.3s ease-out forwards",
      },
      keyframes: {
        fadeIn: {
          "0%": { opacity: 0 },
          "100%": { opacity: 1 },
        },
        slideIn: {
          "0%": { transform: "translateY(10px)", opacity: 0 },
          "100%": { transform: "translateY(0)", opacity: 1 },
        },
      },
    },
  },
  plugins: [require("@tailwindcss/forms"), require("@tailwindcss/rtl")],
} satisfies Config;