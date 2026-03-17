import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// In Docker, BACKEND_URL is set to http://backend:8000 via environment.
// Locally (without Docker), it falls back to localhost.
const backendUrl = process.env.BACKEND_URL ?? "http://localhost:8000";

export default defineConfig({
  plugins: [react()],
  server: {
    host: true, // listen on 0.0.0.0 so the container port is reachable
    watch: {
      usePolling: true, // required for hot reload on macOS Docker volume mounts
    },
    proxy: {
      "/entries": backendUrl,
      "/search": backendUrl,
      "/health": backendUrl,
      "/ai": backendUrl,
    },
  },
});
