/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        navy: {
          900: '#0a192f',
          800: '#0f2744',
          700: '#17365d',
          600: '#1e4878'
        },
        aqua: {
          500: '#06b6d4',
          400: '#22d3ee',
          300: '#67e8f9'
        }
      }
    },
  },
  plugins: [],
}
