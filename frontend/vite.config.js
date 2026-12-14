import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    port: 5173,
    // En Docker sobre Windows/WSL los cambios de archivos montados se detectan por sondeo.
    watch: process.env.VITE_USAR_POLLING === "true" ? { usePolling: true, interval: 300 } : undefined,
  },
  test: {
    environment: "node",
    include: ["src/**/*.test.{js,jsx}"],
    reporters: ["default", "junit"],
    outputFile: { junit: "reportes/junit-frontend.xml" },
  },
});
