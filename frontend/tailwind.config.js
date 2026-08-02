/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        // Lenny brand color palette
        background: {
          DEFAULT: "#0f0f13",
          secondary: "#1a1a24",
          tertiary: "#22222f",
        },
        surface: {
          DEFAULT: "#1a1a24",
          hover: "#22222f",
          active: "#2a2a3d",
        },
        border: {
          DEFAULT: "#2e2e42",
          light: "#3a3a52",
        },
        accent: {
          DEFAULT: "#7c6af7",
          hover: "#9585f9",
          muted: "#4a3f9f",
          foreground: "#ffffff",
        },
        text: {
          primary: "#f0effe",
          secondary: "#9491b4",
          muted: "#5e5c7a",
        },
        success: "#4ade80",
        warning: "#fbbf24",
        error: "#f87171",
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
        mono: ["JetBrains Mono", "Fira Code", "monospace"],
      },
      animation: {
        "fade-in": "fadeIn 0.15s ease-out",
        "slide-up": "slideUp 0.2s ease-out",
        "slide-in-right": "slideInRight 0.2s ease-out",
        "blink": "blink 1s step-end infinite",
        "pulse-accent": "pulseAccent 2s cubic-bezier(0.4, 0, 0.6, 1) infinite",
      },
      keyframes: {
        fadeIn: {
          "0%": { opacity: "0" },
          "100%": { opacity: "1" },
        },
        slideUp: {
          "0%": { opacity: "0", transform: "translateY(8px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        slideInRight: {
          "0%": { opacity: "0", transform: "translateX(20px)" },
          "100%": { opacity: "1", transform: "translateX(0)" },
        },
        blink: {
          "0%, 100%": { opacity: "1" },
          "50%": { opacity: "0" },
        },
        pulseAccent: {
          "0%, 100%": { opacity: "1" },
          "50%": { opacity: "0.6" },
        },
      },
      borderRadius: {
        "xl": "0.75rem",
        "2xl": "1rem",
        "3xl": "1.5rem",
      },
      boxShadow: {
        "glass": "0 4px 32px rgba(0,0,0,0.4), inset 0 0 0 1px rgba(255,255,255,0.06)",
        "accent": "0 0 20px rgba(124,106,247,0.25)",
        "card": "0 2px 16px rgba(0,0,0,0.3)",
      },
    },
  },
  plugins: [],
}
