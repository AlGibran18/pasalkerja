import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

const api = "http://localhost:8000";

export default defineConfig({
  plugins: [react()],
  // The security policy allows no inlined fonts.
  build: { assetsInlineLimit: 0 },
  server: { proxy: { "/ask": api, "/pages": api }, fs: { allow: [".."] } },
});
