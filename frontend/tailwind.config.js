/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: {
          950: '#0B1220',
          900: '#101a2e',
          800: '#16213b',
        },
        brand: {
          50: '#eef4ff',
          100: '#dbe6fe',
          300: '#93b4fd',
          400: '#6690fb',
          500: '#3d6bf5',
          600: '#2850dc',
          700: '#1f3fae',
        },
        accent: {
          400: '#2dd4bf',
          500: '#14b8a6',
        },
      },
      fontFamily: {
        display: ['"Space Grotesk"', 'sans-serif'],
        body: ['"Inter"', 'sans-serif'],
      },
      boxShadow: {
        card: '0 1px 2px rgba(16,26,46,0.06), 0 8px 24px -8px rgba(16,26,46,0.12)',
      },
    },
  },
  plugins: [],
}
