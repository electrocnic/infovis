import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  // Relative asset URLs, so dist/ works from any path on any static web server.
  base: './',
  plugins: [react()],
})
