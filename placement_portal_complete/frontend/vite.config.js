import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";

const proxyTarget = process.env.VITE_PROXY_TARGET || "http://127.0.0.1:5002";

export default defineConfig({
  plugins: [vue()],
  server: {
    host: "0.0.0.0",
    port: 5173,
    proxy: {
      // Same-origin /api in dev → avoids CORS and fixes localhost vs 127.0.0.1 mismatches
      "/api": {
        target: proxyTarget,
        changeOrigin: true,
      },
    },
  },
});

