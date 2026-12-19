/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      fontFamily: {
        sans: ['Inter', 'ui-sans-serif', 'system-ui', 'sans-serif'],
      },
      colors: {
        brand: {
          900: '#0b1220',
          800: '#111a2e',
          700: '#18233d',
        }
      },
      boxShadow: {
        glow: '0 10px 30px rgba(99, 102, 241, 0.25)',
      }
    },
  },
  plugins: [],
}
