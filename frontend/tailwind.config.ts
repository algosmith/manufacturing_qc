import type { Config } from "tailwindcss";

export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        notion: {
          bg: "#FFFFFF",
          "bg-secondary": "#F7F7F5",
          text: "#37352F",
          "text-secondary": "#787774",
          border: "#E3E2E0",
          hover: "#EFEFED",
        },
        status: {
          online: "#2ECC71",
          offline: "#E74C3C",
          warning: "#F39C12",
          unknown: "#B2B0AD",
        },
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
        mono: ["JetBrains Mono", "Fira Code", "monospace"],
      },
    },
  },
  plugins: [],
} satisfies Config;
