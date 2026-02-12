import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        ink: "#0A0A0A",
        charcoal: "#1A1A1A",
        graphite: "#2D2D2D",
        slate: "#525252",
        pewter: "#737373",
        silver: "#A3A3A3",
        mist: "#D4D4D4",
        smoke: "#E5E5E5",
        paper: "#FAFAFA",
      },
      fontFamily: {
        editorial: ["var(--font-editorial)", "Georgia", "serif"],
        lemon: ["var(--font-lemon)", "system-ui", "sans-serif"],
        body: ["var(--font-lemon)", "system-ui", "sans-serif"],
      },
    },
  },
  plugins: [],
};

export default config;
