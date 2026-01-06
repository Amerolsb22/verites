/** @type {import('tailwindcss').Config} */
module.exports = {
  darkMode: 'class', // 🌙 Enable manual dark mode toggle
  content: [
    "./pages/**/*.{js,ts,jsx,tsx}",
    "./components/**/*.{js,ts,jsx,tsx}"
  ],
  theme: {
    container: {
      center: true,
      padding: '2rem',
    },
    extend: {
      colors: {
        primary: {
          light: '#3AB0FF',
          DEFAULT: '#007AFF',
          dark: '#0051A3',
        },
        dark: {
          DEFAULT: '#121212',
        },
      },
      fontFamily: {
        sans: ['Inter', 'ui-sans-serif', 'system-ui'], // Clean fonts
      },
    },
  },
  plugins: [
    require('@tailwindcss/typography'), // Optional, for better text layouts
    require('@tailwindcss/forms'),      // Optional, better form inputs styling
  ],
}
