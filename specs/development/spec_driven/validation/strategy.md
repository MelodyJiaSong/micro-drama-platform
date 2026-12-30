# Validation strategy — spec_driven

适用范围为 `projects/spec_driven/`。开发约定见 [.agents/references/project/development.md](../../../../.agents/references/project/development.md)。按改动选择受影响的检查项。接口、界面和授权边界见[项目规格](../final_specs/spec.md)。

## 检查范围

重点核对页面、文件读写和作用域。涉及开发提示的变更须同时检查非开发项目隔离。

| Level | File | Why |
|---|---|---|
| Acceptance criteria | `acceptance_criteria.md` | 29 ACs in Gherkin Given/When/Then per primary flow. |
| BDD scenarios | `bdd_scenarios.md` | Feature-level user-perceived behaviors broader than ACs (15 Features, ~620 lines). |
| Unit tests | `unit_tests.md` | 131 cases across 12 module groups (backend libs + frontend components). |
| System tests | `system_tests.md` | 27 SYS-NN end-to-end scenarios (Playwright + httpx). |
| Security | `security.md` | 22 SEC-NN probes with CWE/CVE citations; CSRF, traversal, sandbox, XSS, single-404 enumeration policy. |
| Performance | `performance.md` | 7 PERF-NN budgets anchored to NFR-1, NFR-2, NFR-3 + 4 derived budgets. |
| Accessibility | `accessibility.md` | 25 A11Y-NN checks WCAG 2.1 AA; manual walkthrough trigger. |

## Per-level summary

### Acceptance criteria (29 ACs)

- 11 Feature clusters: file reader, tree consumer-walk, extension+size cap, Origin/Host validation, file writer, stale-write 409, per-Q/A inline edit, regen prompt assembly, regen size policy, build-prompt UI, promotions, parse-fallback Error Boundary, sidebar+breadcrumb, boot smoke, localhost-only bind.
- AC-11 split into six sub-scenarios — proves every Origin/Host gate path including the dev-server proxy contract.
- AC-13..15 cover the FR-7b 409 stale-write conflict path with the exact `{detail: {kind: "stale_write", current_mtime}}` shape.
- AC-25 includes a static-grep ban on `try { return <Foo/> } catch` per `.agents/references/validation/development.md` move 9.

### BDD scenarios (15 Features, ~620 lines)

- 浏览、编辑、固定条目、按范围组装提示、授权与项目边界。
- Build-prompt feature exercises BOTH the proxied dev-server flow AND the load-bearing pre-rewrite shape sent direct to backend → 403 (move 11). Dropping the Vite `configure` hook fails a test — no silent re-introduction of the run `spec_driven-006` bug.

### Unit tests (131 cases, 12 groups)

1. safe_resolve / path sandbox (traversal, ADS, Windows reserved, 8.3, Vite CVE-2025-62522)
2. file_reader (extension allowlist, size cap, security headers)
3. file_writer (atomic write, body validation, 409 stale-write)
4. tree_walker (uniform `children` field — consumer-walk regression — move 2)
5. api_security (Origin/Host allow-list; pre-rewrite `localhost:5173` direct → 403, post-rewrite → 200 — move 11)
6. Development prompts, mode header, selected modules, input, pins, scope protection and size limits.
7. promotions (parse_promoted_text, idempotent post/delete, stage_folder allowlist)
8. api routes (PUT/POST/DELETE 405 surface, 415, 413, 404 single status)
9. frontend qaParser (interactive + autonomous-mode `*(judgment call ...)*` — move 10 fixture rotation)
10. frontend linkResolver (relative resolution, broken-link detection)
11. frontend QaErrorBoundary (real React class, `componentDidCatch` actually fires — move 9)
12. frontend autonomousMode + localStorage cross-tab `storage` event

### System tests (27 SYS-NN, 869 lines)

- SYS-1 boot smoke; SYS-2..6 every render mode via Playwright deep-link (move 8); SYS-7..8 editor + per-Q inline edit; SYS-9..11 regen-prompt small/warn/413; SYS-12 autonomous toggle persistence + cross-tab `storage`; SYS-13 QaView Error Boundary against malformed real-shape; SYS-14..15 safe_resolve probes; SYS-16 Origin/Host + DNS rebind; **SYS-16b** dev-server proxy parity (boots Vite + backend; tests pre-rewrite-403 and proxied-200 — move 11); SYS-17 `make run` localhost-only bind; SYS-18..27 verb whitelist, extension/size caps, sidebar structural sanity, project-page master Regenerate, broken-link spans NOT `<a>`, save-error banner persistence, pin verbatim survival, NFR-3 latency budget, 409 stale-write, manual-walkthrough handoff.
- SYS-16b 在开发服务器上核对代理转发与后端来源检查。

### Security (22 SEC-NN, ~285 lines)

- SEC-1 至 SEC-16 与 SEC-20 覆盖文件边界、来源校验和提示范围。
- 5 blocker (3-round cap): SEC-17 (single-404 enumeration), SEC-18 (nosniff + Content-Disposition), SEC-19 (verb whitelist), SEC-21 (pre-proxy-rewrite shape → 403 — move 11), SEC-22 (vite.config.ts rewrite hook static check).
- Vite **CVE-2025-62522** explicitly cited; CWE-22, CWE-59, CWE-66, CWE-79, CWE-178, CWE-204, CWE-352, CWE-350, CWE-434, CWE-668, CWE-693, CWE-749, CWE-754, CWE-770, CWE-1188 covered.

### Performance (7 PERF-NN, ~230 lines)

- PERF-1 `/api/tree` p95 < 250 ms at canonical scale (NFR-1).
- PERF-2 `/api/file` p95 < 100 ms <500 KB (NFR-2).
- PERF-3 initial app load p95 < 2 s (NFR-3).
- PERF-4 `/api/regen-prompt` p95 < 500 ms.
- PERF-5 `PUT /api/file` 50 KB p95 < 150 ms.
- PERF-6 tree_walker +100-file degradation ≤ 1.15× ratio.
- PERF-7 sidebar mount on 10 000 leaves p95 < 250 ms (severity `warning` for v1 — no virtualization).
- Method: `httpx.Client` (sync) ≥30 iterations after warm-up; p50/p95/max; Playwright `performance.measure` for frontend.

### Accessibility (25 A11Y-NN, ~250 lines)

- 22 Mandatory blockers + 3 Recommended warnings.
- Tree pattern, breadcrumb + `aria-current`, keyboard parity, focus visibility, icon-only button names, editor labeling, dirty / save-error / 409 / Copy live regions, dark `<pre>` contrast vs light chrome contrast, QaView non-color cues, soft-wrap toggle, reduced-motion, forced-colors, heading hierarchy, landmarks, 200% zoom.
- A11Y-17 wires `validation.requires_manual_walkthrough` per general.md principles 4–5.

## Cross-cutting concerns

- 涉及固定条目时验证 `promoted.md` 仍然是输入，已固定内容保留。对照实际承诺检查遗漏。
- **运行模式覆盖**　按 `apps/ui/playwright.config.ts` 中的 `run-prod` 和 `run-frontend` 分别验证 `apps/ui/e2e/dogfood.spec.ts` 的关键操作。
- **Header-mutating-layer middleware tests (development.md move 11):** unit-test set covers pre-rewrite (raw `localhost:5173` direct → 403) AND post-rewrite (rewritten Origin → 200) shapes. SYS-16b covers the proxied flow end-to-end.
- 根据实际检查记录结果和未覆盖项。保留项目要求的运行证据。
- **平台差异**　按实际文件系统和权限验证并发写入、链接和目录联接。在缺少平台能力时记录跳过原因和未覆盖的行为。

## 按变更类型选取验证范围

| Kind | Levels |
|---|---|
| `backend_api` | acceptance + unit + system + security |
| `backend_lib` | unit + security (sandbox-relevant only) |
| `frontend_component` | bdd + unit + accessibility |
| `frontend_route` | bdd + system + accessibility |
| `boot_smoke` | system (SYS-1) — `critical` severity, no revision rounds |
| `e2e_profile` | system + accessibility |
| `regen_assembly` | unit + system + security (SEC-20) |
| `makefile_target` | system (SYS-17 + SYS-1) + security (SEC-13) |

## 结果

保留验证命令、结果、未覆盖范围和必要的后续核验。原始项目输入以及 `promoted.md` 的固定内容需要完整保留。
