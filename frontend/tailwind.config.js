/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{vue,js,ts}"],
  theme: {
    extend: {
      colors: {
        paper: {
          50: "#FCFAF5",
          100: "#FAF7F0",
          200: "#F3EEDF",
          300: "#E8E0CB",
        },
        ink: {
          900: "#0F1B2E",
          800: "#1A2D4A",
          700: "#2A4061",
          600: "#3E5577",
          500: "#5C7090",
        },
        ember: {
          600: "#A93F14",
          500: "#C8501E",
          400: "#DA6831",
          300: "#E78757",
        },
        sage: {
          600: "#557758",
          500: "#6A8B6F",
          400: "#86A28A",
        },
        bone: "#8B8478",
      },
      fontFamily: {
        display: ['"Newsreader"', "Georgia", "serif"],
        body: ['"Public Sans"', "system-ui", "sans-serif"],
        mono: ['"JetBrains Mono"', "ui-monospace", "monospace"],
      },
      boxShadow: {
        page: "0 1px 0 rgba(15,27,46,0.06), 0 12px 32px -16px rgba(15,27,46,0.18)",
        ink: "0 2px 0 #1A2D4A",
      },
      borderRadius: {
        sm: "3px",
      },
    },
  },
  plugins: [],
};
