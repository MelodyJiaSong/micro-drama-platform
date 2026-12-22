/// <reference types="vitest" />
import { defineConfig, type ProxyOptions } from "vite";
import react from "@vitejs/plugin-react";
import { execFileSync } from "node:child_process";
import { resolve } from "path";
import { readFileSync } from "node:fs";
import { forwardedOrigin } from "./devProxyOrigin";

// Only these reviewed documents belong on the management site. Never expose the directory.
const reviewFiles = new Map(["test_case.schema.json", "blind_input.schema.json", "review/TC-0004.json", "review/TC-0037.json"].map(
  file => ["/eval-review/" + file.split("/").at(-1), resolve(__dirname, "../../../../specs/development/ai_video_management/_internal/eval_suite", file)] as const
));

export default defineConfig({
  plugins: [react(), {
    name: "eval-review",
    generateBundle() {
      for (const [url, path] of reviewFiles) this.emitFile({type: "asset", fileName: url.slice(1), source: readFileSync(path)});
    },
    configureServer(server) {
      server.middlewares.use((request, response, next) => {
        const path = reviewFiles.get(request.url?.split("?")[0] ?? "");
        if (!path || (request.method !== "GET" && request.method !== "HEAD")) return next();
        response.setHeader("Content-Type", "application/json; charset=utf-8");
        response.end(readFileSync(path));
      });
    },
  }, {
    name: "eval-case-admission",
    enforce: "pre",
    transform(_source, id) {
      if (id.endsWith("/_internal/eval_suite/admission.json")) {
        for (const name of ["definitions", "presentation", "scoring", "image_scopes", "common_review", "measurements", "measurement_examples", "assessment", "retired", "replays", "workspace"]) {
          this.addWatchFile(resolve(id, "../" + name + ".json"));
        }
        execFileSync("python", ["-m", "apps.case_admission_job.main"], {
          cwd: resolve(__dirname, "../.."), stdio: "inherit",
        });
      }
    },
  }],
  build: { outDir: resolve(__dirname, "..", "api", "static"), emptyOutDir: true, sourcemap: true },
  server: {
    host: "127.0.0.1",
    port: 5174,
    proxy: (() => {
      const target = `http://127.0.0.1:${process.env.BACKEND_PORT || "8766"}`;
      const rewriteOrigin: ProxyOptions = {
        target,
        changeOrigin: true,
        configure: (proxy) => {
          // Only the dev page's own requests take the backend's Origin (see devProxyOrigin.ts);
          // a foreign page's Origin is forwarded as-is and the backend refuses its writes.
          proxy.on("proxyReq", (proxyReq, req) => {
            const origin = forwardedOrigin(req.headers.origin, req.socket.localPort, target);
            if (origin !== undefined) proxyReq.setHeader("origin", origin);
          });
          proxy.on("proxyRes", (upstream, req, res) => {
            // An SSE response never ends by itself. Release the backend socket
            // when its browser tab leaves instead of retaining an orphan stream.
            if (req.url?.split("?")[0] === "/api/events") res.once("close", () => upstream.destroy());
          });
        },
      };
      return { "/api": rewriteOrigin };
    })(),
  },
  test: {
    environment: "jsdom",
    environmentOptions: { jsdom: { url: "http://127.0.0.1:8766" } },
    globals: true,
    setupFiles: ["./test/setup.ts"],
    include: ["test/**/*.test.{ts,tsx}", "src/**/*.test.{ts,tsx}"],
    pool: "forks",
    poolOptions: {
      forks: {
        execArgv: ["--no-experimental-webstorage"],
      },
    },
  },
});
