import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

const api = "http://localhost:8000";

export default defineConfig(({ mode }) => {
  const demo = mode === "demo";
  return {
    plugins: [react()],
    base: demo ? "/pasalkerja/" : "/",
    // Like the site of the demo, answer 404 for an address without a file.
    appType: demo ? "mpa" : "spa",
    // The security policy allows no inlined fonts.
    build: { assetsInlineLimit: 0, outDir: demo ? "dist-demo" : "dist" },
    server: { proxy: { "/ask": api, "/pages": api }, fs: { allow: [".."] } },
  };
});
