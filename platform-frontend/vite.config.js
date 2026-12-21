import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    host: '127.0.0.1',
    port: 5173,
    strictPort: true,
    proxy: { '/api': process.env.PLATFORM_LOCAL_API_URL || 'http://127.0.0.1:8000' },
  },
  preview: {
    host: '127.0.0.1', port: 5173, strictPort: true,
    proxy: { '/api': process.env.PLATFORM_LOCAL_API_URL || 'http://127.0.0.1:8000' },
  },
  // Preserve previous outputs; build never deletes files from the worktree.
  build: { sourcemap: false, emptyOutDir: false },
})
