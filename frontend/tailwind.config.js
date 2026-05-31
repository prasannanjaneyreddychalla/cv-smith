/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Google Slides-inspired color palette
        'google-blue': '#1A73E8',
        'google-blue-hover': '#1765CC',
        'google-green': '#1E8E3E',
        'google-red': '#D93025',
        'surface': '#F8F9FA',
        'border': '#DADCE0',
        'text-primary': '#202124',
        'text-secondary': '#5F6368',
      },
      fontFamily: {
        sans: ['Google Sans', 'Roboto', 'sans-serif'],
      },
    },
  },
  plugins: [],
}
