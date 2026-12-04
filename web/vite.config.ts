import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

// In Docker, Nginx sends /api to the backend. For `npm run dev` this proxy does it.
export default defineConfig({
  plugins: [react()],
  server: { port: 5173, proxy: { "/api": "http://localhost:8000" } },
});
