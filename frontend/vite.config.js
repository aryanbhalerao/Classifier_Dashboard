import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// During development, proxy /api calls to the Django dev server so the
// frontend and backend can run on separate ports without CORS friction.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/api": "http://127.0.0.1:8000",
    },
  },
});
