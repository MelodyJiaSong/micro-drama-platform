# Specification — spec_driven

共用开发约定见 `.agents/references/project/development.md`。当前工程入口是 `apps/api/` 和 `apps/ui/`，共用代码在 `libs/`，生产静态文件在 `apps/api/static/`。

## Goal

项目资料浏览器服务于 `specs/{task_type}/{task_name}/` 和共用约定。用户可以浏览、编辑、固定条目，并为选中的软件开发产物组装更新提示。

## Out of scope (v1)

- Authentication, multi-user access, deployment beyond `localhost`.
- Live event-feed of pipeline runs / file watchers / auto-refresh.
- Search across artifacts.
- 代替用户在网页内执行开发项目的更新提示。
- Diff / version history beyond what `git` already provides.
- IPv6 (`[::1]`) — uvicorn binds IPv4-only.
- Cross-port LAN binding (`0.0.0.0`).
- A user-toggleable theme picker (light-only per `.agents/references/project/development.md`).
- Server-side persistence of UI preferences (autonomous toggle is per-tab in `localStorage`; soft-wrap toggle is per-render).

## User roles & primary flows

使用者为本机项目作者。

1. **Browse:** open the SPA at `http://127.0.0.1:8765/` (single-process) or `http://127.0.0.1:5173/` (Vite dev), navigate the recursive sidebar, click a file, see it render in the main pane.
2. **Edit a whole file:** click ✎ Edit in the toolbar, modify the textarea, Save (Ctrl+S) or Discard.
3. **Edit a Q/A pair in `interview/qa.md`:** click the ✎ on a single Q or A block (color-differentiated), edit in place, Save.
4. **Pin / unpin atomic items:** click 📌 next to a Q/A pair, an FR/NFR/AC block, or a recommendation bullet to add it to `<stage>/promoted.md`. Pins survive future regeneration.
5. **Build a regen prompt for one stage:** open the per-stage Regenerate `<details>` panel, select modules, toggle autonomous mode, click "Build prompt", copy the assembled prompt from the inline visible bordered block.
6. **Build a regen prompt for the whole project:** open `/project/{type}/{name}`, select stages and modules, click "Build prompt", copy.

## Functional requirements

### Backend — read path

**FR-1.** FastAPI backend at `127.0.0.1:8765` (IPv4 loopback only — never `0.0.0.0`). Single-process mode also serves the SPA bundle from `apps/api/static/`.

**FR-2.** `EXPOSED_TREE` definition (the union of paths the backend will serve and let the SPA edit):
- `AGENTS.md` 与 `CONVENTIONS.md`。
- 共用 `.agents/skills/`、`.agents/agents/` 和 `.agents/references/`。

- `specs/**` and `projects/**` (under repo root).

**FR-3.** `GET /api/tree` returns a recursive JSON shape `{type: "section", name, path, children: [...]}`. Every non-leaf has a `children: []` field; leaves have `type: "file"` and no `children`. Top-level sections: "Agent Conventions & Shared Context" and "Specs". *(Lesson from run `spec_driven-20260502-clean` consumer-walk: uniform `children` field, never `task_type.projects` / `project.stages`.)*

**FR-4.** `GET /api/file?path=<rel>` returns `{path, content, mtime, bytes}` for a file inside `EXPOSED_TREE`. Allowed extensions: `.md`, `.json`, `.yaml`, `.yml`, `.jsonl`, `.txt`, `.png`, `.jpg`. Disallowed extensions return **415**. Files >1 MB return **413**. Path outside `EXPOSED_TREE` returns **404** (single status — no enumeration side-channel).

**FR-5.** Every successful `GET /api/file` carries headers `X-Content-Type-Options: nosniff` and `Content-Disposition: attachment` (defense-in-depth against content-sniffing exploits per OWASP).

**FR-6.** `GET /api/stages?project_type=&project_name=` 只对 `development` 返回 `libs/common/stages.py` 的可选产物目录。每项含 `id, label, folder, invocation, modules`。前端按 `folder` 或 `id` 识别同一项。其他项目返回空表，读取失败时允许重试。

### Backend — write path

**FR-7.** `PUT /api/file` accepts `{path, content}` for a file inside `EXPOSED_TREE`. Same path-sandbox + extension allowlist + 1 MB body cap as the reader. Atomic write via temp file + `os.replace`. Returns `{bytes, mtime}` on success.

**FR-7b.** `PUT /api/file` honors `If-Unmodified-Since: <RFC7232-mtime>`. If the on-disk mtime is newer, returns **409** with `{detail: {kind: "stale_write", current_mtime}}` so the SPA can show a "file changed under you — reload?" banner. *(Dossier rec #3.)*

**FR-8.** `PUT /api/file` validates the body's first 16 bytes as plain text (no NUL bytes, valid UTF-8) for the text extensions. Image extensions (`.png`/`.jpg`) are NOT writable — `PUT` to an image path returns **415**. SVG is NOT in the allowlist (treated as code-execution vector).

**FR-9.** Every state-changing endpoint listed in NFR-6 validates `Origin` and `Host` headers. Allow-list at the bound port: `{http://127.0.0.1:<port>, http://localhost:<port>}` for `Origin` and `{127.0.0.1:<port>, localhost:<port>}` for `Host`. Anything else (missing, foreign, wrong port, IPv6) → **403** (CSRF / DNS-rebind defense). Loopback aliases admit because they resolve to the same socket.

**Dev-server proxy contract:** under `make run-frontend`, the Vite proxy MUST rewrite `Origin` to `http://127.0.0.1:8765` (and `changeOrigin: true` rewrites `Host` to the target) so the backend gate sees a same-shape request in both runtime modes. The backend allow-list is NOT widened to the dev-server port; the rewrite happens at the proxy boundary.

### Backend — regen prompt assembly

**FR-10.** `POST /api/regen-prompt` accepts `{project_type, project_name, stages: string[], modules: {stage_id: string[]}, autonomous: bool}` and returns `{prompt, warning, selected_stages_count, follow_ups_count, autonomous, bytes}`.

只允许 `development`，选择的项目名、产物和模块必须有效，显式空选或未知项返回 422。未传模块时使用所选项的完整模块集合。

**FR-11.** The assembled prompt MUST:
- (a) Open with the literal first line `# EXECUTION MODE: AUTONOMOUS` or `# EXECUTION MODE: INTERACTIVE`. No header → INTERACTIVE.
- (b) Inline `revised_prompt.md` (or `raw_prompt.md` if no revised yet) verbatim.
- (c) 按月列出 `user_input/follow_ups/*.md` 的文件名。已完整收入 `revised_prompt.md` 的当月内容只出现一次，缺少的原文按月附上。`follow_ups_count` 与月文件数量一致。
- (d) For each selected stage, include the stage's invocation hint + module list + any non-empty `<stage>/promoted.md` inlined verbatim under "Pinned items (MUST survive regeneration)".
- (e) 以 `### Constraints` 标明当前更新范围、`AGENTS.md` 和 `CONVENTIONS.md`。项目历史保留供核对，已失效指令不作为执行依据。

**FR-12.** Size policy: warn-don't-truncate. `bytes <= 50 KB` → `warning: null`. `50 KB < bytes < 1 MB` → `warning: {kind: "approaching_ceiling", bytes, soft_limit: 51200}`. `bytes >= 1 MB` → **413** with `{detail: {kind: "too_large"}}`. *(Dossier: convergent — never silently truncate.)*

### Backend — promotions / pinning

**FR-13.** `POST /api/promote` accepts `{project_type, project_name, stage_folder, source_file, item_id, item_text}` where `stage_folder ∈ {interview, findings, final_specs, validation}` (allowlist). Appends the pin to `specs/{type}/{name}/{stage_folder}/promoted.md`. Returns `{status, item_id}`. Stage 6 (project code) does NOT support promotion in v1 — different granularity story.

**FR-14.** `DELETE /api/promote` accepts `{project_type, project_name, stage_folder, item_id}` and removes the pin. Returns `{status, item_id}`. If the item doesn't exist, idempotent 200.

### Frontend — sidebar & navigation

**FR-15.** 左栏统一遍历 `node.children`。顶层为 “Agent Conventions & Shared Context” 和 “Specs”。只有 `specs/development/{name}/` 下由 FR-6 识别的目录有 `stage_id`，其余目录正常展开，不能从同名目录推导其他项目的工作流。

**FR-16.** Breadcrumb above the main pane (NOT inside the sidebar). Current crumb rendered as plain text with `aria-current="page"`. *(Convergent prior-art pattern.)*

**FR-17.** Deep-link / bookmarkable URL: `/file/<encoded path>` mounts the file in the main pane. Direct paste of any such URL renders the file with the sidebar collapsed-to-current.

**FR-18.** Keyboard navigation: `Ctrl/Cmd+Shift+E` focuses sidebar tree; arrows traverse; `Enter` opens. Floor-level VS Code parity.

### Frontend — reader (per render mode)

**FR-19.** `MarkdownView`: react-markdown + rehype-sanitize (default schema; raw HTML dropped) + rehype-highlight. Internal links (relative paths) resolve against the current file's directory; external `http(s)` opens in new tab; broken links render as muted spans (NOT `<a>`) with a `title` tooltip.

**FR-20.** `QaView`: discrete color-differentiated blocks for `interview/qa.md` — Round → category → Q/A pair. Q tinted blue, A tinted green, category badge in header. Per-Q and per-A ✎ inline edit pencil.

**FR-21.** `JsonlView`: each line parsed independently and rendered as a collapsible JSON object. Parse failures show the raw line + an inline parse-error badge.

**FR-22.** `CodeView`: `.json`, `.yaml`, `.yml` rendered in a monospace block with syntax highlighting. Dark fixed palette (intentional carve-out from the light-theme rule per `.agents/references/project/development.md`).

**FR-23.** `ImagePlaceholder`: `.png`/`.jpg` rendered as a placeholder card showing filename + size + "binary content not previewed."

**FR-24.** `ParseFallback`: every render component is wrapped in a real React Error Boundary class (`componentDidCatch` / `getDerivedStateFromError`, NOT `try { return <Foo/> } catch`). On render failure, fallback shows the raw text in a `<pre>` with a banner explaining the parse error. *(Dossier rec #4 — generalized from QaErrorBoundary.)*

### Frontend — editor

**FR-25.** ✎ Edit toggle in the file-pane toolbar switches view → editor. Editor is a textarea (full file content), not split-pane / WYSIWYG. *(Dossier: keep-it-simple for canonical-input artifacts.)*

**FR-26.** Save controls: Save (Ctrl+S) / Discard (revert to last-saved) / Close-editor (return to view; warns if dirty).

**FR-27.** Dirty indicator: filled dot `●` in toolbar AND `*` in `document.title`. `beforeunload` guard while dirty. *(Convergent — VS Code, GitHub web, MkDocs.)*

**FR-28.** Save-error banner: persistent inline banner above the textarea (NOT a toast — toasts mid-recovery are an anti-pattern). Re-Save retries; banner clears on success.

**FR-29.** Concurrency: editor sends `If-Unmodified-Since: <last-loaded-mtime>`. On 409, banner says "file changed externally — Reload?" with a Reload button that fetches the latest content (and discards in-memory edits).

**FR-30.** Per-Q/A inline edit (in `QaView`): clicking ✎ on a Q or A opens a small inline editor scoped to that block. Save persists back to the same `qa.md` via `PUT /api/file` (full-file write, not patch). Mutually exclusive with file-level Edit (the file-level toggle is disabled while a per-block edit is open).

### Frontend — regenerate panels

**FR-31.** 开发项目文件页显示所属产物的更新面板。模块默认全选，允许取消。目录无法读取或所选模块为空时禁用组装。

**FR-32.** `/project/development/{name}` 提供多项选择。其他项目仅浏览资料，禁止提供软件更新提示。

**FR-33.** Build prompt UI:
- (a) Section-breakdown summary line beside the "Build prompt" button: `{N} stages selected, {K} follow-ups inlined, autonomous={…}, {bytes} KB`.
- (b) On warning (50 KB < bytes < 1 MB): yellow banner above the prompt block.
- (c) On 413 (≥1 MB): build-error banner; prompt block NOT rendered.
- (d) On success: bordered `regen-prompt-block` rendered inline (NO inner `<details>`). Header bar: "Assembled prompt" title + "Wrap" toggle (default ON, per-render preference, NOT persisted) + prominent **Copy** button (label flips to "Copied!" for ~1.5s; `aria-live="polite"`; fixed min-width to prevent label-flip layout shift).
- (e) `<pre>` body: `font-size: 13px`, `line-height: 1.55`, `max-height: 520px`. Soft-wrap on by default; toggle off restores horizontal scroll.

**FR-34.** Autonomous-mode toggle persists in `localStorage` under `spec_driven.autonomous_mode.v1`. Default off (interactive). Same value drives per-stage and project-page panels via the native `storage` event.

### Frontend — pinning

**FR-35.** 📌 toggle next to each pinnable atomic item (Q/A pair, FR-NN / NFR-NN / AC-NN / SYS-NN block, recommendation bullet). Calls `POST /api/promote`; unpin calls `DELETE /api/promote`.

**FR-36.** Pinned items render with a small 📌 indicator in the artifact view; clicking shows the source pin file path.

### Cross-cutting

**FR-37.** 按 `CONVENTIONS.md` 的「更新与数据保护」执行。只处理所选范围，保留用户输入、手工修改、其他会话的工作、固定内容、共享源、变更记录和审计。方法与验证取决于任务和证据。

**FR-38.** 记录实际变更和验证结果。选择产物不会授予清空目录的权限。

**FR-39.** `Makefile` targets: `install` / `install-backend` / `install-frontend` / `run-backend` / `run-frontend` / `run-prod` / `run` (alias for `run-backend`) / `build-frontend` / `test-backend` / `test-frontend` / `e2e` / `boot-smoke` / `clean`. Every target binds `127.0.0.1` (NEVER `0.0.0.0`).

**FR-40.** Cross-cutting project-output rules from `.agents/references/project/development.md` apply: light-theme app chrome (no `prefers-color-scheme: dark` overrides), dark `<pre>` carve-outs allowed for code/regen-prompt blocks.

**FR-41.** 执行模式的含义见 `CONVENTIONS.md` 的「Regeneration prompts & autonomous mode」。

**FR-42.** Landing project picker at route `/`. Renders WITHOUT the sidebar — full-width main pane. Lists every `{task_type, task_name}` pair derived from the tree's "Specs" section's first two child levels (e.g., `development/spec_driven`, `development/ai_video_management`, `ai_video/<name>`). Each row is a clickable link. Clicking a project (a) sets `activeProject = "{type}/{name}"` in `localStorage` under the key `spec_driven.active_project.v1`, and (b) navigates to `/project/{type}/{name}` (FR-32). On any non-landing route the sidebar mounts and a "← Back to projects" link in the sidebar header (above the tree, NOT a treeitem so it does not interfere with the FR-18 keyboard contract) clears `activeProject` and navigates back to `/`. Active-project state is also re-derived from URL parameters whenever a project-scoped route loads directly: `/project/:projectType/:projectName`, `/stage/:projectType/:projectName/:stage`, and `/file/specs/{type}/{name}/...` all repopulate `activeProject` so deep-links and bookmarks survive a fresh browser. Routes that do not name a project (`/file/AGENTS.md`, `/file/.agents/...`) read `activeProject` from `localStorage`; if unset, the sidebar still renders but the Specs section is empty. (Added by follow-up 012; supersedes the prior behavior where `/` rendered both the sidebar and an inline project list.)

### Prompt Lab (added by follow-up 016)

**FR-43.** Prompt Lab 独立展示 `prompt_lab/{category}/{task}/prompt.md`，不依赖已选项目。

- **Sandbox.** `prompt_lab/` is added as an allowed top-level root in `safe_resolve` and `exposed_tree.is_inside`, so the generic `GET/PUT /api/file` serve read + update + create-in-existing-category for `prompt_lab/*.md`. The generic `DELETE /api/file` stays 405 (verb whitelist unchanged); file deletion is exposed only through the `prompt_lab/`-scoped endpoint below. `specs/`/`projects/` deletion is NOT opened up.
- **Overview.** `GET /api/prompt-lab` returns `{categories: [{name, entries: [{path, name, title, meta, source, expected, prompt}]}]}`, parsed from each md: `title` = first H1; `meta` = the `Stack / Est / Output` line; `source` / `expected` = the `**Source:**` / `**Expected result:**` link lines; `prompt` = the first fenced code block (the copy-paste prompt).
- **Create.** `POST /api/prompt-lab/file` `{category, filename, content}` ensures the category dir under `prompt_lab/`, refuses overwrite (409), validates the slug + `.md` extension, and writes atomically. Returns the write result.
- **Delete.** `DELETE /api/prompt-lab/file` `{path}` deletes a single `.md` whose path resolves inside `prompt_lab/`. 404 if absent.
- **UI.** Route `/prompt-lab`, reachable from the landing page. Rendered as the app's standard two-column `app-root` layout (amended by follow-up 017): a left `.sidebar` lists categories → task items (with a "← Home" link and a "+ New" button); the `.main-pane` shows the selected task. Viewing/editing is **inline within this page** (amended by follow-up 019): selecting a task fetches its content (`GET /api/file`) and renders it with `Renderer` (highlighted prompt block + Copy button + click-to-edit preserved); a detail toolbar offers ✎ Edit (swaps to the inline `Editor`, saving via `PUT /api/file` with the `If-Unmodified-Since` 409 guard) and Delete (confirmed); "+ New" opens the inline editor on the created file. The page never navigates to `/file/{path}` (doing so previously swapped in the spec project's sidebar — the bug 019 fixes); the global `/file/prompt_lab/...` route still works for deep-links. *(Superseded the original follow-up-016 full-width tile grid.)*
- **Prompt highlight + click-to-edit + copy (amended by follow-up 018).** When the reader renders a `prompt_lab/` md, the copy-paste prompt code block renders highlighted (primary artifact) with a **Copy** button (copies the prompt text; `stopPropagation` so it doesn't also trigger edit), and clicking the block switches the file into edit mode (the existing whole-file editor). The Prompt Lab detail pane carries the same Copy action.
- **Fixed 3-section task structure (added by follow-up 018).** Every `prompt_lab/` task `.md` follows the order: title + `Stack/Est/Output` meta, then `✨ 1. Expectation — what you'll get`, `▶️ 2. How to run`, `🔗 3. Source & references` (carrying the `**Source:**` + `**Expected result:**` links), then the `## 📋 COPY-PASTE PROMPT` block. The webapp's new-prompt template seeds this structure; the overview parser is unchanged (keys on the `**Stack:**` / `**Source:**` / `**Expected result:**` lines + first fenced block).

### Prompt Lab autonomous execution (added by follow-up 020)

**FR-44.** Each Prompt Lab item is its own workspace folder `prompt_lab/{category}/{task}/` containing `prompt.md`; the overview parser walks `{category}/*/prompt.md`, create makes `{cat}/{slug}/prompt.md`, delete removes the whole item folder.

- **Execute.** `POST /api/prompt-lab/execute {path}` 在对应条目的 `workspace/` 运行 `PROMPT_LAB_RUNTIME` 所选的 Kimi / Codex，并在 `decisions.jsonl` 记录关键决定。默认 Kimi。返回 `{state, run_id, path}`，重复执行返回 409，运行时不可用返回 503。
- **Run state.** `GET /api/prompt-lab/run?path=...` → `{state (idle|running|succeeded|failed|stopped), run_id, started_at, ended_at, exit_code, output, decisions[], files[]}`. Run state persists in `status.json`; pid-liveness reconciles a stale "running".
- **Stop.** `POST /api/prompt-lab/stop {path}` best-effort kills the process tree.
- **UI portal.** The item detail has a ▶ Execute / ⏹ Stop button and a run panel that polls while running and shows the status badge, the **autonomous decisions** the session made (question → decision + why), the live session output, and the generated files. The overview also carries a per-item `run_state`.

## Non-functional requirements

- **NFR-1.** `GET /api/tree` returns within 250 ms for the canonical scale (50 projects × 200 files = 10 000 leaves).
- **NFR-2.** `GET /api/file` returns within 100 ms for files <500 KB.
- **NFR-3.** Initial app load (HTML + JS + first `/api/tree` + first `/api/file`) < 2 s on localhost.
- **NFR-4.** All Python in `libs/` is strongly typed, OOP-modeled, with `@dataclass(frozen=True)` for immutable containers. `str | None`, never `Optional[str]`.
- **NFR-5.** `EXPOSED_TREE` is the only path-resolution surface. No file-read or file-write code path bypasses it.
- **NFR-6.** 本机写入范围仅含文件编辑、更新提示请求、固定条目、项目删除与 Prompt Lab 对应的文件、执行和停止接口，见项目 README。
- **NFR-7.** `Origin` and `Host` validation on every state-changing route. Foreign / missing / wrong-port → **403**.
- **NFR-8.** No raw HTML in markdown render path. `rehype-sanitize` default schema; raw HTML dropped.
- **NFR-9.** SVG NOT in extension allowlist (code-execution vector).
- **NFR-10.** Symlinks / Windows junctions refused outright (since `EXPOSED_TREE` is curated). 404, no realpath leak.
- **NFR-11.** Path traversal probes (`..`, percent-encoded, ADS, Windows reserved names, 8.3 short names, mixed slashes) all collapse to **single 404** (no existence oracle).
- **NFR-12.** **Vite CVE-2025-62522** (trailing-backslash bypass) explicitly defended: reject literal `\`, `:`, NUL byte before `realpath` resolution.
- **NFR-13.** Markdown XSS via raw `<script>` AND via event-handler / `javascript:` URIs — both stripped by sanitizer.
- **NFR-14.** Single-process mode (`make run-prod`) serves the SPA bundle from `apps/api/static/`. No second process required.
- **NFR-15.** 固定条目 `promoted.md` 是须保留的输入。
- **NFR-16.** Light-theme app chrome per `.agents/references/project/development.md`. `:root { color-scheme: light; }` only; no `@media (prefers-color-scheme: dark)` on chrome. Dark `<pre>` palettes inside `.regen-prompt-block`, `.markdown-view pre`, `.code-view pre` are intentional carve-outs (validated WCAG AA).

## Acceptance criteria summary

29 ACs in `validation/acceptance_criteria.md`. Highlights:

- **AC-1..2:** GET /api/file happy path + traversal probes → single 404.
- **AC-3:** GET /api/tree returns recursive `children` shape; consumer-walk passes.
- **AC-4..6:** Render-mode dispatch (markdown, Q/A, code, image placeholder, parse-fallback).
- **AC-7:** Editor save round-trip (textarea → PUT → reload shows new content).
- **AC-8:** Per-Q inline edit round-trip; mutual exclusion with file-level edit.
- **AC-9:** Dirty indicator dot + title `*` + `beforeunload` guard while dirty.
- **AC-10:** PUT 1.5 MB body → 413 `{kind: "too_large"}`.
- **AC-11:** Origin/Host validation: foreign → 403; loopback aliases (`localhost` ↔ `127.0.0.1`) → 200; raw `localhost:5173` direct-to-backend → 403; proxied `make run-frontend` flow → 200.
- **AC-12:** PATCH/DELETE on `/api/file` → 405.
- **AC-13..15:** Stale-write conflict (PUT with stale `If-Unmodified-Since` → 409 + reload banner).
- **AC-16..18:** 验证开发项目更新提示的模式、后续修订、固定条目、范围与保护规则。非开发项目不能取得这类提示。
- **AC-19:** Regen-prompt size policy (50 KB warn, 1 MB → 413).
- **AC-20..21:** Build-prompt UI (inline visible block, header-bar Copy, soft-wrap toggle, breakdown line, warning banner).
- **AC-22..23:** Autonomous toggle persistence + cross-tab `storage` event sync.
- **AC-24..25:** Promotion roundtrip (POST then DELETE), parse-fallback Error Boundary on `qa.md` malformed input.
- **AC-26..27:** Sidebar structural sanity (≥N leaves under each top-level section), broken-link span (NOT `<a>`).
- **AC-28..29:** `make run-prod` boot smoke + `make run` localhost-only bind.

## Open questions

- **OQ-1.** Concurrency header: `If-Unmodified-Since` (RFC 7232 mtime) vs `If-Match` (sha-based ETag). Recommended: mtime in v1, ETag deferred.
- **OQ-2.** Per-block edit conflict policy in `QaView` when two Q-edits race. Recommended: last-write-wins per Q with a banner; defer better resolution to v2.
- **OQ-3.** Soft-wrap toggle persistence — explicitly off per follow-up 002, but users find reset jarring. Re-confirm in a future round.
- **OQ-4.** Refuse symlinks outright vs `realpath`-and-re-verify. Recommended: refuse outright (simpler, EXPOSED_TREE is curated).
- **OQ-5.** Dossier rec #1 (byte/line count chip near Copy button) — implement as a small `<span class="regen-size-chip">` or fold into the breakdown line? Recommended: fold into existing breakdown line.
- **OQ-6.** Stage-6 promotion granularity (per-file? per-symbol?) — deferred to v2.
- **OQ-7.** Theme picker — out of scope for v1; revisit if a sibling project needs the affordance.
- **OQ-8.** IPv6 (`[::1]`) bind — uvicorn IPv4-only in v1; revisit if dual-stack ever lands.
- **OQ-9.** Cross-port LAN bind (`0.0.0.0`) — explicitly out of scope; SEC-20 audit prevents accidental introduction.

(Pinned-item check: `final_specs/promoted.md` did not exist at run start; nothing to preserve verbatim.)
