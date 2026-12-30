# Raw prompt — spec_driven

Captured: 2026-05-02
Task type: development
Task name: spec_driven

---

> Build a spec-driven solution. We need an `agent_team` Claude agent team to help with spec-driven work.

> **High-level rules.** All spec-driven documents must be saved in a root-level folder called `specs`. Under `specs`, the layout is `specs/{task_type}/{task_name}/...`. `task_type` is an enum — could be `development`, `ai_video`, or other types. `task_name` is the project name for a development project.

> **First project: `spec_driven`.** It's a solution to facilitate the spec-driven workflow we're trying to create here.

> **High-level workflow.**
> 1. The user enters an initial prompt about the task; Claude revises it. Both raw and revised prompts go in a `user_input/` folder under `specs/development/spec_driven/`.
> 2. Next stage: interview questions and answers — saved in an `interview/` folder.
> 3. Use revised user input + interview Q&A to do research, save results in a `findings/` folder.
> 4. Use all the above to generate the spec, in a `final_specs/` subfolder.
> 5. Generate a validation strategy based on the final spec, save in a `validation/` folder.
> 6. Use specs to execute the plan and use validation artifacts to validate execution along the way in a streaming fashion — real-time, iterative feedback until execution is complete and there are no validation errors.

> **The `spec_driven` project provides readonly capability for:**
> 1. Claude settings, CLAUDE.md, shared context for all spec_driven projects.
> 2. A project-level view: left nav with two big sections — "Claude Settings & Shared Context" and "Projects" — under which `Projects/development/spec_driven/` shows the subfolders (user_input, interview, findings, final_specs, validation).

---

## Clarifications captured during intake

**Viewer stack:** FastAPI backend + React frontend. Single project with `backend/` and `frontend/` subfolders inside `projects/spec_driven/`.

**Viewer scope:** strictly readonly — view files in left nav, no write actions, no run controls. Just a markdown/file viewer.

**Agent team decomposition (3 manager roles only — let Claude do the rest directly):**
- `agent_team__interview_manager` — does NOT ask questions itself. Understands the use case, identifies probe categories, dynamically builds an interviewer team where each individual interviewer is good at asking questions in a certain category, and coordinates the team to ask multi-choice questions across all categories until the team agrees the use case is crystal clear and explicit.
- `agent_team__research_manager` — does NOT do research itself. Figures out which areas to research, always focused on business and use cases, dynamically builds a research team with multiple researchers, and coordinates them to do the best research and save results in a findings file.
- `agent_team__validation_manager` — builds a validation team. Validates the job from multiple levels: high-level acceptance criteria, BDD (behavior-driven design), unit tests / system tests at lower code level, etc. The team should have an opinion on the best strategy to validate the result generated from specs and ensure all issues are captured and fixed during the process.

**No specific agents for:**
- The prompt-revision step (Claude does it directly).
- The spec-compilation step (Claude takes revised input + interview + findings and generates the spec directly).
- The execution step (Claude uses spec + validation strategy to generate the actual project, validating along the way until done).

**Q&A UX:** the interview team should ask the user using a single-choice / multi-choice format, like Claude Code's planning mode (i.e., via the `AskUserQuestion` tool).

# Follow-ups 2026-05

<!-- Consolidated monthly log. New follow-ups APPEND a `## NNN` section
     below; a new file starts only when the month rolls over. -->


---

## 001 — 2026-05-02 09:58:22 — editable-webapp

Summary: Drop the strictly-readonly constraint. The viewer becomes an interactive editor for every artifact in its exposed tree, surfaces a colored-block Q&A view for `interview/qa.md`, and provides per-stage and per-project regeneration-prompt panels with an autonomous-mode toggle. The autonomous-mode contract is recorded in `CLAUDE.md`.

### New / changed requirements

#### 1. End the readonly constraint

- Every file currently rendered by the viewer is now also **editable in place**.
- Editing UX target: friendly enough that a non-developer can patch a Q/A or spec section without touching a text editor outside the app.
- Default mode is "view"; an explicit ✎ Edit toggle on the file pane switches to an editor for the same file. Save / Discard / Close-editor controls are visible. Save calls a new `PUT /api/file` that uses the same sandbox/path rules as the existing reader.

#### 2. Colored-block Q&A view for `interview/qa.md`

- When the active file is an `interview/qa.md`, render the structure (`## Round N` → `### category` → `**Q:** …` / `- A: …`) as discrete, color-differentiated blocks instead of a flat markdown render.
- Question blocks use one tint, answer blocks use another, the category gets a badge.
- Each Q and each A is independently editable in place — clicking pencil on a single Q or A opens a small editor scoped to that block, with Save persisting back to the same `qa.md` file via `PUT /api/file`.
- Plain markdown editing of the whole `qa.md` remains available via the file-level Edit toggle.

#### 3. Per-stage "Regenerate prompt" panel

- On every stage file, surface a collapsible "Regenerate" panel that lets the user kick off a copy-paste regeneration prompt for that stage.
- Panel contents:
  - Module checkboxes for the artifacts produced by that stage (default: all checked).
  - "Autonomous mode" toggle (persisted in `localStorage`, default off).
  - An expandable widget that shows the assembled copy-paste prompt with a Copy button.
- Prompt assembly happens server-side at `POST /api/regen-prompt` and pulls in the current `revised_prompt.md` plus all `follow_ups/*.md` so the user is always copying the freshest intent.

#### 4. Project parent page with master regen panel

- New route: `/project/{type}/{name}` showing the project's stage map and a single master regeneration panel.
- The master panel lets the user select **which stages and which modules to regenerate** (default: all). It produces a single combined copy-paste prompt that walks the chosen stages in order.
- Same autonomous-mode toggle as the per-stage panel; same `localStorage` setting drives both.

#### 5. Autonomous-mode contract (documented in `CLAUDE.md`)

- The pasted regen prompt opens with one of two headers:
  - `# EXECUTION MODE: AUTONOMOUS` — Claude must NOT call `AskUserQuestion`, must use best judgment for any ambiguity (recording the choice inline in the artifact), and must produce every requested artifact in a single uninterrupted run before stopping. Use case: user kicks off a full regen and walks away.
  - `# EXECUTION MODE: INTERACTIVE` — default behavior, may use `AskUserQuestion`.
- This contract is documented under a new `## Regeneration prompts & autonomous mode` section of `CLAUDE.md` so future Claude sessions interpret pasted regen prompts correctly.

#### 6. Backend additions

- `PUT /api/file` — sandboxed write to a path inside the existing exposed tree, atomic-replace via temp file + rename, same size/extension/symlink rules as `GET /api/file`.
- `GET /api/stages?project_type=&project_name=` — returns the canonical six-stage definition with per-stage module list (drives the regen panel UI).
- `POST /api/regen-prompt` — body `{project_type, project_name, stages[], modules{}, autonomous}` → returns `{prompt}` ready to paste into Claude Code.

### Out of scope for this follow-up

- No "run Claude inline" — regeneration prompts are still copy-paste into Claude Code CLI. The webapp does not call out to the model.
- No diff / version history beyond what git already provides.
- No live file watcher / auto-refresh.
- No multi-user, no auth — localhost-only stays per the existing security model.


---

## 002 — 2026-05-03 02:54:50 — friendly-regen-copy-ui

Summary: Make the assembled regeneration prompt friendly to read and easy to copy. Once "Build prompt" succeeds, the prompt is shown immediately (no inner `<details>` to expand) inside a bordered block with a header bar that carries the title, a soft-wrap toggle, and a prominent **Copy** button right next to the prompt body.

### New / changed requirements

#### 1. The assembled prompt is visible by default after build

- The current behavior wraps the prompt in an inner `<details>` element labelled "View assembled prompt", so the user has to click twice (Build prompt → expand details) before they can see or copy the text. Drop the inner `<details>`.
- Once `POST /api/regen-prompt` succeeds, render the prompt inline directly inside the (still-collapsible) outer Regenerate panel.
- The outer panel itself remains a default-collapsed `<details>` titled "Regenerate" (FR-42 unchanged on that point); only the **inner** prompt-viewer collapse goes away.

#### 2. Header bar above the prompt body with prominent Copy button

- Render the assembled prompt inside a bordered block (`regen-prompt-block`) consisting of a header bar followed by the `<pre>` body.
- Header bar contents (left → right):
  - "Assembled prompt" title.
  - A "Wrap" checkbox toggle (soft-wrap on/off; default on).
  - A prominent green primary-style **Copy** button. Label flips to "Copied!" for ~1.5s on click; `aria-live="polite"` for screen readers. Fixed minimum width so the label flip does not shift layout.
- The Copy button moves out of the actions row beside the "Build prompt" button. The actions row keeps "Build prompt" + the section-breakdown summary line (FR-42d), but no longer carries a duplicate Copy button.

#### 3. Soft-wrap toggle for the prompt body

- The prompt `<pre>` defaults to soft-wrap on (`white-space: pre-wrap; word-break: break-word`) so long lines remain readable in narrow panes without horizontal scroll.
- Toggling the header-bar "Wrap" checkbox off restores the original `pre` behavior with horizontal scroll for code-style review.
- The toggle is a per-render UI preference; it is NOT persisted to `localStorage`.

#### 4. Readability tweaks on the prompt body

- Bump font-size from 12px → 13px and line-height to 1.55 for the `<pre>` body.
- Bump max-height from 480px → 520px.
- Keep the existing dark code-style background.

#### 5. Behavior preserved

- The summary line (`{N} stages selected, {K} follow-ups inlined, autonomous={…}, {bytes} KB`) per FR-42d still renders, in the actions row beside the "Build prompt" button.
- The size-warning banner per FR-42e still renders above the prompt block when the API returns a non-null `warning`.
- The 50 KB warn / 1 MB hard-ceiling size policy per FR-14c is unchanged. On 413 the prompt block is not rendered at all (a build-error banner shows instead).
- The same Copy → "Copied!" label-flip semantics are preserved; the button now lives inside the header bar.
- The autonomous-mode toggle, module checkboxes, and stage selection live unchanged inside the outer Regenerate `<details>`.

### Out of scope for this follow-up

- No syntax highlighting of the assembled prompt text (it's already a markdown-ish render; copying verbatim is what matters).
- No client-side persistence of the wrap toggle.
- No "Download as file" affordance — Copy still goes through the clipboard.
- No change to `POST /api/regen-prompt` request/response shape or to `regen_prompt.py` server-side prompt assembly.


---

## 003 — 2026-05-03 13:36:25 — make-run-backend-frontend

Summary: Split the `Makefile` `run` story into two distinct dev-server targets — `make run-backend` (the existing FastAPI on `127.0.0.1:8765`) and `make run-frontend` (the Vite dev server on `127.0.0.1:5173`) — so the operator can launch each tier in its own terminal during development.

### New / changed requirements

#### 1. `make run-backend` target

- Behaves identically to the current `make run`: `cd backend && python main.py`, binding `127.0.0.1:8765`.
- The pre-existing `run` target stays in place as a backend-only alias so AC-29 / SYS-17 (which spell `make run` literally and assert localhost-only binding) remain valid without text edits.

#### 2. `make run-frontend` target

- Launches the Vite dev server: `cd frontend && npm run dev`.
- The dev server already binds `127.0.0.1:5173` in `frontend/package.json` (`vite --host 127.0.0.1 --port 5173`); the Makefile target inherits that. No LAN bind. No new ports.
- This target is a developer convenience for hot-reload work on the React side. Production / single-process serving (FR-39 `run-prod`) is unchanged.

#### 3. Spec / README updates

- `final_specs/spec.md` FR-39: add `run-backend` and `run-frontend` to the published target list.
- `projects/spec_driven/README.md` Run section: add a short "Run backend + frontend separately (dev)" subsection naming both targets.
- No new acceptance criteria, system tests, or BDD scenarios. `make run` semantics are unchanged; the new targets are additive dev convenience and do not introduce a new behavior worth a dedicated test gate (the underlying `python main.py` and `npm run dev` already have their own coverage).

### Out of scope

- Combined "run both at once" target (the operator can open two terminals; concurrent-process orchestration via `&` / `tmux` / `concurrently` is intentionally not added).
- Auto-proxy from the Vite dev server to `127.0.0.1:8765` for `/api/*`. Not needed for v1; the frontend dev experience for `spec_driven` is primarily exercised against the single-process `make run-prod` build.


---

## 004 — 2026-05-03 13:36:25 — light-theme-and-loopback-403-fix

Summary: (a) Apply the new repo-wide **light-theme rule** (added to `CLAUDE.md` under "Project rules") to the spec_driven webapp by removing every `@media (prefers-color-scheme: dark)` override on app chrome and switching `:root { color-scheme }` from `light dark` to `light`. The rule itself is cross-project and lives in `CLAUDE.md`, NOT in this project's spec — this follow-up is the spec_driven *application* of the rule. (b) Fix the `403 forbidden` the user hits when clicking "Build prompt" while the SPA is opened at `http://localhost:8765/` instead of `http://127.0.0.1:8765/` — the Origin/Host middleware's strict string compare treats `localhost` as a foreign origin even though both literals resolve to the same loopback socket.

### (a) Light-theme — repo-wide rule, applied here

#### Where the rule lives

The cross-project preference ("webapps default to a light theme; no `prefers-color-scheme: dark` overrides on app chrome") is documented in `CLAUDE.md` under `## Project rules (under projects/)`. It is NOT a spec_driven-specific decision and MUST NOT be re-derived from this follow-up by future regenerations of `spec_driven`'s spec — the source of truth is `CLAUDE.md`.

#### What this follow-up changes in spec_driven

- `projects/spec_driven/frontend/src/styles.css`:
  - `:root { color-scheme: light dark; }` → `:root { color-scheme: light; }`.
  - Deleted every `@media (prefers-color-scheme: dark) { ... }` block targeting `body`, `aside.sidebar`, `.toolbar`, `.markdown-view`, `.qa-view`, `.regen-panel`, and `button`.
  - Kept the dark `<pre>` code-block colors inside `.regen-prompt-block` (`#0d1117` / `#c9d1d9` / `#161b22`) and the dark `.markdown-view pre` / `.code-view pre` palette — those are intentional per NFR-16 / A11Y-11 (validated for WCAG AA contrast). The CLAUDE.md rule explicitly carves these out.
- No spec FR/NFR is added — theme is now a CLAUDE.md-level rule, and the spec already describes the visual hierarchy in functional terms.

### (b) Origin/Host middleware: accept loopback equivalents

#### Bug

`projects/spec_driven/backend/libs/api_security.py` compares request `Origin` and `Host` headers byte-for-byte against the bound `http://127.0.0.1:8765` / `127.0.0.1:8765`. The browser sends whatever the user typed in the address bar, so opening the SPA at `http://localhost:8765/` and clicking "Build prompt" produces `Origin: http://localhost:8765` → middleware returns `403 forbidden`. (Independent: when the user runs `make run-frontend` and accesses Vite at `http://127.0.0.1:5173/`, the resulting cross-port `Origin: http://127.0.0.1:5173` is *intentional* cross-origin and stays a 403; that case is out of scope for v1.)

#### Why validation didn't catch it

`backend/tests/unit/test_api.py` covers four cases for the guarded mutation routes:

1. no `Origin` header → 403 (`test_put_without_origin_returns_403`).
2. `Origin: http://evil.example.com` → 403 (`test_put_with_foreign_origin_returns_403`).
3. `Host: evil.com` → 403 (`test_put_with_bad_host_returns_403`).
4. `Origin: http://127.0.0.1:8765` + `Host: 127.0.0.1:8765` → 200 (`test_put_with_legitimate_origin_succeeds`).

`validation/acceptance_criteria.md` AC-11, `validation/bdd_scenarios.md` "Cross-origin save attempt", and `validation/system_tests.md` SYS-16 all assert the same shape: hostile-domain → 403 and exact-127.0.0.1 → 200. None exercise `Origin: http://localhost:PORT` / `Host: localhost:PORT`. The realistic developer-flow case ("I typed `localhost` in the address bar") was simply absent from the gate — the spec prose treated `localhost` and `127.0.0.1` as interchangeable (NFR-3, NFR-7) but never tested that interchangeability against the middleware's literal string compare. That's a coverage gap, not a logic flaw in any individual test.

#### Fix

- Extend `BoundOrigin` with two methods producing **allow-lists** instead of a single string: `origin_allow_list()` and `host_allow_list()`. When the bound host is a loopback literal (`127.0.0.1` or `localhost`), both literals are admitted at the bound port; otherwise the allow-list collapses to the single bound value. IPv6 (`::1`) is intentionally NOT added in v1 — uvicorn binds IPv4-only and IPv6 traffic does not reach it.
- `OriginHostMiddleware` precomputes the two allow-sets in `__init__` and replaces the equality check with `in` membership.
- 403 branches stay byte-identical for foreign / missing values, preserving CSRF defense.

#### Spec / validation updates

- `final_specs/spec.md` FR-9: explicitly admit the loopback equivalence for `localhost` ↔ `127.0.0.1` at the bound port.
- `validation/acceptance_criteria.md` AC-11: extend with two new "Then" branches asserting `Origin: http://localhost:8765` + `Host: localhost:8765` → **200** and that any other host literal still → 403.
- `backend/tests/unit/test_api.py`: add `test_put_with_localhost_origin_succeeds` and `test_post_regen_prompt_with_localhost_origin_succeeds`.

### Out of scope (this follow-up)

- A user-toggleable theme picker in spec_driven. v1 stays light-only per the new CLAUDE.md rule.
- Cross-port dev-mode CORS between Vite (5173) and FastAPI (8765). v2 concern.
- IPv6 loopback (`[::1]`). uvicorn is bound IPv4-only.


---

## 005 — 2026-05-03 14:09:17 — light-theme-rule-into-shared-refs

Summary: Move the light-theme rule (added to `CLAUDE.md` under `## Project rules (under projects/)` by follow-up 004) out of `CLAUDE.md` and into a NEW shared-refs hierarchy that mirrors the existing per-stage `agent_refs/` layout, so cross-cutting spec-driven project rules can accumulate in one structured place instead of inflating `CLAUDE.md`. The light-theme rule is the seed entry; future cross-project rules land in the same hierarchy.

### Why

`CLAUDE.md` is the rules-and-conventions surface for the harness as a whole. Per-project / per-task-type behavioral rules (light-theme app chrome, future analogues) should live next to the existing per-stage institutional memory under `.claude/agent_refs/`, not as bullets inside `CLAUDE.md`'s "Project rules" section. This keeps `CLAUDE.md` focused on workflow contracts and lets project rules accumulate the same way validation / interview / research lessons do — `general.md` for task-type-agnostic principles, `<task_type>.md` for task-type-specific ones, surgical updates over wholesale rewrites.

### New hierarchy

`.claude/agent_refs/project/` — new sibling of `agent_refs/{interview,research,validation}/`. Layout:

- `.claude/agent_refs/project/general.md` — project-level rules that apply to ALL spec-driven projects regardless of `task_type`. Required reading at the start of every coordinated stage (2, 3, 5) and at every stage-6 work unit.
- `.claude/agent_refs/project/<task_type>.md` (e.g., `development.md`, `ai_video.md`) — task-type-specific project rules. Loaded selectively: `development.md` is required reading only when the current task has `task_type=development`; same pattern for `ai_video.md`. Missing files are not loaded; this matches the existing convention where validation/`ai_video.md` does not exist.
- `.claude/agent_refs/project/development.md` — created by this follow-up to host the light-theme rule, the seed entry.
- `.claude/agent_refs/project/ai_video.md` — NOT created in this follow-up (no content yet); will be added when the first `task_type=ai_video` cross-cutting rule emerges.

Why a sibling under `agent_refs/` rather than a new top-level folder: the spec_driven webapp's `EXPOSED_TREE` already exposes `.claude/agent_refs/**/*.md` for view+edit (per `CLAUDE.md → ## Stage playbooks and reference docs`), so the new files are visible and editable through the existing UX with zero webapp changes. The semantic distinction (stage refs vs project refs) is carried by the subfolder name, not by a separate top-level concept.

### What this changes in `CLAUDE.md`

- `## Project rules (under projects/)`: the bullet **"UI theme: light only..."** is removed. In its place, a one-line forward pointer notes that cross-cutting project rules now live under `.claude/agent_refs/project/{general.md, <task_type>.md}`. Other bullets in that section (one folder per project, backend/frontend layout, Python conventions, README requirement, etc.) stay where they are — they are workflow conventions for the harness, not accumulating institutional memory.
- `## Stage playbooks and reference docs`: extended to describe the new `agent_refs/project/` sibling alongside the existing per-stage subfolders. The reading-rules paragraph adds: at every coordinated stage AND every stage-6 work unit, the parent additionally reads `agent_refs/project/general.md` (always) and `agent_refs/project/<task_type>.md` (when present), and records both paths in the same `pre_reading_consulted` array as the stage refs.
- The `EXPOSED_TREE` glob (`.claude/agent_refs/**/*.md`) already covers the new subfolder — no spec_driven backend or frontend code needs to change.

### What this changes in `.claude/agent_refs/project/`

- New file `general.md`: documents what the folder is for, the loading contract, the surgical-update protocol (mirrors the existing per-stage `general.md` files), and a placeholder "Common principles" section that is intentionally empty in v1 (no rule yet applies to BOTH `development` AND `ai_video` outputs in a way that isn't already a workflow contract in `CLAUDE.md`).
- New file `development.md`: hosts the light-theme rule verbatim, plus the existing carve-out for intentional dark `<pre>` surfaces (regen-prompt panel, code-block palettes), plus the source citation (originated from follow-up 004 of run `spec_driven`). Future development-task project rules append here.

### What this changes in `specs/development/spec_driven/`

- `user_input/revised_prompt.md`: the "Light-theme app chrome" cross-cutting-constraints bullet is updated to reference the new location (`.claude/agent_refs/project/development.md`) instead of `CLAUDE.md → Project rules`. The substantive rule and the carve-outs are unchanged. "Last regenerated" line bumped.
- `changelog.md`: a new "Follow-up 005" entry is appended documenting this restructure.
- No spec FR / NFR / AC / BDD / system-test / unit-test / security / performance / accessibility line is added or removed — the rule's substance (light app chrome, dark `<pre>` carve-outs, no `prefers-color-scheme: dark` on app chrome) is unchanged. The styles.css and api_security.py changes from follow-up 004 are unaffected.

### What this does NOT change

- The light-theme rule itself (substance, scope, carve-outs) — only its storage location.
- Follow-up 004's record. The historical prose in `004-...-light-theme-and-loopback-403-fix.md` continues to say "the source of truth is `CLAUDE.md`" because that was true at the time it was written; this follow-up 005 supersedes the location aspect. Future readers see the evolution by reading 004 then 005.
- The spec_driven webapp's `EXPOSED_TREE` definition or the tree walker. The existing `**/*.md` glob covers the new subfolder.
- The autonomous-mode contract, regeneration semantics, pinning rules, or any other state-surface rule.
- `task_type=ai_video`. No `ai_video.md` is created; the file appears only when an actual cross-cutting rule for that task type emerges.

### Out of scope (this follow-up)

- Migrating any of the *other* "Project rules" bullets from `CLAUDE.md` (Python conventions, backend/frontend folder layout, README requirement, etc.) into the new hierarchy. Those are workflow conventions for the harness; they stay in `CLAUDE.md` unless the user explicitly asks to move them.
- Promoting the new `agent_refs/project/general.md` to mandatory pre-reading for stages 1 and 4 (intake / spec compilation). Those stages are parent-direct without team coordination, and the `general.md` contents are sufficiently slim in v1 that a missing-read in those stages is not a critical failure. If non-trivial general-project rules accumulate later, this can be revisited.
- Editing follow-up 004's prose to reflect the new location. Follow-ups are append-only records of intent at the time they were written.


---

## 006 — 2026-05-03 14:27:03 — vite-proxy-origin-rewrite-and-validation-gap-prevention

Summary: Two coupled changes. (a) Apply **Option A** for the `localhost:5173 → 8765` Build-prompt 403: make the Vite dev-server proxy rewrite the `Origin` header to match the backend's bound origin, so the strict-Origin gate in `api_security.py` stays uniform across `make run-prod` (single process, same-origin) and `make run-frontend` (cross-port via Vite proxy). The backend gate is unchanged. (b) Capture the **class of failure** that allowed this bug to ship past validation as **institutional memory** in the shared `.claude/agent_refs/validation/` refs, so any future development task with multi-mode runtime / reverse-proxy / Origin-style middleware is forced to test the dev-flow shape and forced to question every "v1 out of scope" carve-out at stage 5. The user-stated priority is (b); (a) is the proximate fix.

### (a) The proximate bug fix — Vite proxy rewrites Origin

#### Root cause

Browser at `http://localhost:5173/` sends `Origin: http://localhost:5173` on the proxied `POST /api/regen-prompt`. Vite's default proxy preserves that Origin while rewriting Host (when `changeOrigin: true`) — but the backend sees `Origin: http://localhost:5173` and the allow-list is `{http://127.0.0.1:8765, http://localhost:8765}` (loopback aliases at the bound port, per follow-up 004). Mismatch → 403. The same flow under `make run-prod` (browser at `localhost:8765`, fetch is same-origin) sends `Origin: http://localhost:8765` and matches the allow-list → 200. The bug is dev-mode-only.

#### Fix

`projects/spec_driven/frontend/vite.config.ts` proxy block: extend each `/api`, `/file`, `/project` entry from a bare target string to an object with `target`, `changeOrigin: true`, AND a `configure(proxy) => proxy.on('proxyReq', proxyReq => proxyReq.setHeader('origin', 'http://127.0.0.1:8765'))` hook. Both `Host` and `Origin` are now rewritten to the bound origin before the request hits the backend, so the backend gate sees the same shape it sees under `make run-prod`. No backend change.

#### Why not Option B (backend admits 5173)

Widening `BoundOrigin.origin_allow_list()` to include `:5173` would:
- Couple the production gate to a dev-time port choice.
- Trust ANY local service that happens to bind 5173 (e.g., another dev tool the user runs in a separate terminal).
- Hide a real cross-origin shape from the production-strict gate, which would mask future dev-vs-prod drift.

Option A keeps the strict gate intact and pushes the rewrite into the dev tool that owns the proxy boundary. Standard Vite + strict-backend pattern.

#### Why this couldn't have been a stale-bundle / cache problem

`api_security.py` is a backend-only module; rebuilding the frontend bundle has no effect on it. The unit test `test_post_regen_prompt_with_localhost_origin_succeeds` exercises the post-fix code in pytest, so the fix is genuinely on disk and in any restarted backend. The only path that still 403s is the cross-port proxy path — which is exactly the case the follow-up-004 spec carved out.

### (b) The validation-gap class — institutional memory updates

This bug shipped past validation because of three structural gaps in the validation strategy. Each maps to a durable lesson that should not depend on this one bug being remembered.

#### Gap 1 — Spec carved out the dev-flow case as "v1 out of scope"

Follow-up 004's prose: *"when the user runs `make run-frontend` and accesses Vite at `http://127.0.0.1:5173/`, the resulting cross-port `Origin` is intentional cross-origin and stays a 403; that case is out of scope for v1."* The validation gate followed the spec literally — AC-11 and SYS-16 assert what the spec said should pass (single-port loopback) and don't assert what was carved out. The runtime gate cannot fail an assertion the spec never made.

The deeper problem: `make run-frontend` is in the spec's own developer workflow (FR-39 lists it). A "v1 out of scope" decision on a feature in the documented dev workflow is a contract-vs-user-feature gap. Stage 5 strategy should have caught this — *"if FR-39 advertises `make run-frontend` as a supported dev target, then the FR-9 carve-out makes a documented workflow 403 every mutation, and that's a UX bug not an out-of-scope decision."* That pushback didn't happen because no principle in `agent_refs/validation/general.md` told stage 5 to scan for spec carve-outs that conflict with documented workflows.

#### Gap 2 — The Playwright e2e suite is hard-wired to one runtime mode

`projects/spec_driven/frontend/playwright.config.ts:15-21` boots `python ../backend/main.py` directly (single-process at 8765) and pins `baseURL: "http://127.0.0.1:8765"`. There is no second project / webServer entry that boots `make run-frontend` (Vite at 5173 + backend at 8765) and drives the SPA at the dev-server URL. Every Build-prompt e2e scenario (SYS-9 etc.) runs against the mode where Origin already matches the bound port — i.e., the mode that was already working. The mode the user actually exercises is structurally outside the gate.

`agent_refs/validation/development.md` move #1 ("End-to-end browser dogfood is mandatory, not optional") is true but underspecified — it doesn't say "for every runtime mode the spec advertises." A development project with N runtime modes needs N e2e profiles, not 1.

#### Gap 3 — Unit tests mirrored the spec's narrow contract, not the proxied-request shape

`test_post_regen_prompt_with_localhost_origin_succeeds` sends `Origin: http://localhost:8765` + `Host: localhost:8765` — both at the bound port. The realistic developer-flow shape (`Origin: http://localhost:5173` + `Host: 127.0.0.1:8765`) is not tested. Even after Option A's fix, the post-rewrite shape that the backend actually sees IS the same as the existing test (both ports are 8765 after rewrite), but the *missing* test class is "what shape does the backend see in dev mode, and does it pass?" — which would have forced the test author to think about the proxy at all and notice that without the proxy rewrite, the test would NOT have matched reality.

This is `agent_refs/validation/general.md` Principle 1 ("Validate the contract, not the implementation") extended: when a request crosses a reverse proxy or a same-process router that mutates headers, the unit test must simulate the *post-mutation* shape. Mock the proxy if you must; don't mock it away.

#### Lessons to add to `agent_refs/validation/`

1. **`general.md` — new Principle 7: "Question every spec-level 'out of scope for v1' carve-out at stage 5."** A carve-out is the spec author's decision to NOT test a behavior. Stage-5 strategy MUST surface every such carve-out back to the user as: *"this is outside the validation gate; confirm that's intended."* When a carve-out conflicts with another part of the spec (FR-39 lists `make run-frontend`; FR-9 carves out the dev-flow at 5173), that's a contract drift, not an acceptable scoping decision — flag it as a `blocker` for stage 5 sign-off.

2. **`development.md` — new Required move 11: "Multi-mode runtime feature parity."** When the spec defines more than one runtime mode (production single-process, dev-server proxy, …) the e2e suite MUST exercise the same user-facing feature in EVERY advertised mode. Mode count = e2e profile count. A feature that "works in mode A but 403s in mode B" where both modes are documented in the spec is a `blocker`, not a carve-out. Concrete requirement: `playwright.config.ts` (or equivalent) ships one `webServer` / project entry per runtime mode the spec lists in its dev-workflow / Makefile-targets section.

3. **`development.md` — new Required move 12: "Cross-origin / cross-port middleware tests must include the proxied-request shape."** When the backend has `Origin`/`Host`/CSRF middleware AND the dev workflow has any reverse-proxy / dev-server proxy, the unit-test set MUST include at least one case that simulates the proxied request shape (Origin = browser-origin, Host = target-origin, both pre-proxy-rewrite) AND at least one case that simulates the post-proxy-rewrite shape. Without the pre-proxy case, the test set diverges from the dev-flow reality. Without the post-proxy case, you can't tell if the proxy rewrite is wired up.

4. **`development.md` — new severity-table rows.** Multi-mode feature parity gap (mode advertised in spec, not exercised in e2e) → `blocker`. Origin/Host middleware with no proxied-shape unit test when a reverse proxy exists → `blocker`. Spec carve-out conflicting with another spec section → `critical` (caught at stage 5; halts strategy sign-off).

### Surface changes

- `projects/spec_driven/frontend/vite.config.ts` — proxy entries upgraded to objects with `changeOrigin: true` + `configure` hook rewriting `Origin` to `http://127.0.0.1:8765`.
- `.claude/agent_refs/validation/general.md` — Principle 7 added (out-of-scope carve-out scanning).
- `.claude/agent_refs/validation/development.md` — Moves 11 and 12 added; severity table extended with three new rows; cite this follow-up 006 of run `spec_driven` as the lesson source.
- `specs/development/spec_driven/final_specs/spec.md` — FR-9 amended with one sentence: in the `make run-frontend` dev mode, the Vite proxy MUST rewrite `Origin` to the bound origin so the backend gate sees the same shape it sees in `make run-prod`. The spec's "out of scope" disclaimer for the cross-port case from follow-up 004 is removed (the case is now in scope and tested).
- `specs/development/spec_driven/validation/acceptance_criteria.md` — AC-11 extended with one new "When/Then" branch asserting the dev-server-proxy flow returns 200 (under `make run-frontend`, the browser-Origin is `http://localhost:5173` but the backend sees the rewritten shape and admits it).
- `specs/development/spec_driven/validation/system_tests.md` — SYS-16 extended OR a new SYS scenario added that boots `make run-frontend` (Vite at 5173 + backend at 8765) and drives Build-prompt against the dev-server, asserting 200. The actual second Playwright profile wiring is acknowledged as a follow-on implementation task; the SYS-test is the contract.
- `specs/development/spec_driven/validation/strategy.md` — one paragraph added under the existing Origin-validation strategy bullet noting the multi-mode-e2e requirement that follow-up 006 introduces (cross-references the new `agent_refs/validation/development.md` move 11).
- `specs/development/spec_driven/user_input/revised_prompt.md` — Last-regenerated line bumped; "Cross-cutting constraints" bullet about the loopback alias updated to reflect that the dev-server case is now in scope (no carve-out remaining).
- `specs/development/spec_driven/changelog.md` — follow-up 006 entry appended.

### Out of scope (this follow-up)

- Wiring up the actual second Playwright `webServer` / project entry for `make run-frontend`. This is real implementation work (boot two processes, manage port collision, set baseURL = 5173 for the project, share fixtures) that warrants its own pass. The SYS-test text and the agent_refs lesson are added so that *next time* a development task ships and stage 5 runs, the missing profile becomes a `blocker` finding. For spec_driven specifically, the missing profile is a known follow-on; the institutional-memory addition prevents the same gap from recurring on future projects.
- Touching `CLAUDE.md`. The validation lessons live in `agent_refs/validation/`, not in `CLAUDE.md` (per follow-up 005's separation: workflow contracts in `CLAUDE.md`; accumulated institutional memory in `agent_refs/`).
- Re-running stage 5 strategy in full. The agent_refs additions and surgical AC / SYS / strategy patches are the correct surgical-update path per `## Follow-up prompt handling` in `CLAUDE.md`. Full stage-5 regen is user-triggered.
- Migrating other spec carve-outs (e.g., IPv6 `::1`, multi-user auth) into-scope. They remain genuinely out of scope; the new Principle 7 only requires they be re-confirmed with the user at stage 5, not automatically expanded.


---

## 007 — 2026-05-03 16:10:01 — makefile-host-port-flag-mismatch

Summary: Fix `make run-backend` (and `make run-prod`) crashing with `main.py: error: unrecognized arguments: --host 127.0.0.1 --port 8765`. The `Makefile` invokes `python main.py --host $(HOST) --port $(PORT)`, but `backend/main.py` only declares `--no-static`. Host/port are hardcoded constants in `main.py` per SEC-13 / NFR-7 ("Every target binds `127.0.0.1` — NEVER `0.0.0.0`"). Align the `Makefile` to the spec by dropping the unused flags (and the now-orphaned `HOST` / `PORT` variables); do **not** add CLI overrides on `main.py` because that would create a path to bind a non-loopback host and weaken the audit invariant.

### Root cause

- `backend/main.py` (current): `argparse` declares only `--no-static`. `HOST = "127.0.0.1"` and `PORT = 8765` are module-level constants passed straight to `uvicorn.run`. By design — the security model forbids any runtime override that could land at `0.0.0.0`.
- `projects/spec_driven/Makefile` (current, drifted):
  ```make
  HOST := 127.0.0.1
  PORT := 8765
  ...
  run-backend:
      cd backend && $(PY) main.py --host $(HOST) --port $(PORT)
  run-prod: build-frontend
      cd backend && $(PY) main.py --host $(HOST) --port $(PORT)
  ```
  These flags were never declared on `main.py`, so argparse rejects every invocation. Both `run-backend` and `run-prod` are broken; `run` (alias for `run-backend`) is broken transitively.

Follow-up 003's stated contract for `run-backend` was literal: *"Behaves identically to the current `make run`: `cd backend && python main.py`."* The flag form diverged from that contract during a later edit. `final_specs/spec.md` FR-39 lists the target names but does not specify CLI flags, so the spec itself stays correct.

### Fix

`projects/spec_driven/Makefile`:

1. Remove `HOST := 127.0.0.1` and `PORT := 8765` (no remaining references after the flag strip).
2. `run-backend`: `cd backend && $(PY) main.py`.
3. `run-prod`: `cd backend && $(PY) main.py` (still depends on `build-frontend`).

That's the entire change. `main.py` is untouched — host and port stay hardcoded, SEC-13 / NFR-7 invariants intact, no new audit surface.

### Why not "add `--host` / `--port` to `main.py`"

Adding CLI overrides would let `make run-backend HOST=0.0.0.0 PORT=80` bind a LAN-reachable socket. That contradicts the spec's hard rule (FR-39 trailing clause: *"Every target binds `127.0.0.1` (NEVER `0.0.0.0`)."*) and the security model in `README.md` ("Localhost-only, IPv4 (`127.0.0.1`). IPv6 (`[::1]`) and `0.0.0.0` are explicitly out of scope."). The hardcoded constants are the security boundary; do not move it to a flag.

### Out of scope

- Spec, README, BDD, validation: no edits. FR-39 already names the targets and asserts the loopback bind. The `boot-smoke` and Origin/Host tests already assert behavior at `127.0.0.1:8765`; they pass against the un-flagged invocation.
- No new test. The boot-smoke pytest already covers "process starts and serves on `127.0.0.1:8765`," which would have caught this had it run between the divergence and now.


---

## 008 — 2026-05-03 16:36:26 — sidebar-mirrors-specs-and-home-project-link

Summary: Two coupled UI fixes against the current dogfood state.

(a) **Sidebar "Projects" section no longer mirrors `specs/`.** It currently wraps the entire `specs/` tree inside a literal `specs/` folder (so the user sees `Projects > specs > development > spec_driven > <stages>`) AND walks each `projects/{name}/` as a sibling under the same section (so `Projects > spec_driven` appears next to the `specs/` wrapper). FR-15 says the `Projects/{type}/{name}/` subtree shows per-stage subfolders — `{type}/{name}/` should be the *direct* children of "Projects", not nested behind the literal storage-folder name `specs`. Drop the wrapper; drop the parallel `projects/{name}/` walk (FR-15 does not include the project-code output in the sidebar).

(b) **No UI affordance to build a project-wide regen prompt.** `/project/:projectType/:projectName` (FR-32) is reachable only by typing the URL. The Home page lists nothing about discovered projects. Fix: Home derives `{type}/{name}` pairs from the just-loaded tree's "Projects" section and renders a "Build regen prompt" link to `/project/{type}/{name}` per project.

### (a) — sidebar restructure

#### Root cause

`backend/libs/tree_walker.py::_projects_section` does:

```python
specs_dir = self._root / "specs"
if specs_dir.is_dir():
    specs_children = self._walk_filtered(specs_dir, self._is_allowed_leaf)
    children.append({
        "type": "directory", "name": "specs", "path": self._rel(specs_dir),
        "children": specs_children,
    })
for project_dir in self._exposed.project_dirs():
    project_children = self._walk_filtered(project_dir, self._is_allowed_leaf)
    children.append({...})
```

That produces:

```
Projects
├── specs/                          ← wrapper, NOT in spec
│   └── development/
│       └── spec_driven/
│           ├── user_input/, interview/, findings/, final_specs/, validation/
│           └── changelog.md
└── spec_driven/                    ← parallel projects/{name}/, NOT in FR-15
    ├── backend/, frontend/, …
```

FR-15 wants:

```
Projects
└── development/
    └── spec_driven/
        ├── user_input/, interview/, findings/, final_specs/, validation/
        └── changelog.md
```

#### Fix

- Replace `_projects_section` body so its `children` are the direct children of `specs/` walked through `_walk_filtered` — i.e., elide the literal `specs/` directory node. The first level under "Projects" is the task-type; the second is the task-name; from there it's the regular per-stage walk.
- Remove the `for project_dir in self._exposed.project_dirs(): …` loop — `projects/{name}/` is the stage-6 output and is not in the sidebar contract. It remains accessible by the file-API path-sandbox (`is_inside` still admits `projects/...`); only the sidebar visibility goes away.
- Leave `ExposedTree.project_dirs()` and `project_stage_dirs()` defined as-is (no longer called, but trimming public methods is out of scope and risks unrelated regressions).

#### What stays

- Path strings remain canonical filesystem-relative (`specs/development/spec_driven/final_specs/spec.md`, etc.). Only the *name* of the parent visual node changes — paths are unaffected, so `test_tree_walker.py::test_consumer_walk_finds_known_files`, `test_no_path_uses_backslash`, and the deep-link `/file/<encoded path>` (FR-17) all keep working.
- "Claude Settings & Shared Context" section is untouched.

### (b) — Home page lists discovered projects with a regen link

#### Root cause

`/project/:projectType/:projectName` (FR-32) renders the master Regenerate panel (project-wide stages + modules + autonomous toggle + Build prompt). The route is wired in `App.tsx`. **Nothing links to it from inside the app.** The sidebar entries are file/folder treeitems that toggle on click; the Home view is a static blurb. The user has no way to reach the project page short of typing the URL.

#### Fix

`frontend/src/components/Home.tsx`:

- Receive the same `tree` prop it already gets.
- Find the "Projects" top-level section in `tree.children`; its first-level children are task-types, the second-level are task-names. Yield `(type, name)` pairs from that walk. (Pure-frontend derivation — no new API.)
- Render each pair as a link: `<Link to={`/project/${type}/${name}`}>`. Label: `{type}/{name} — Build regen prompt for the whole project`.
- If zero projects are discovered, fall back to the existing "{count} top-level sections loaded" copy.

`react-router-dom` is already a dependency (App.tsx + ProjectPage.tsx import from it). No new dependency; no new API endpoint; no new persisted state.

#### Why Home, not the sidebar entry

- Sidebar treeitems already have a single click action (toggle/open). Repurposing the project `{name}/` node to *navigate* would silently break the toggle UX and conflict with the existing keyboard-nav contract (FR-18: Enter on a directory toggles).
- Home is the default landing view and is empty real estate today; it's the natural place to put a project index.

### Out of scope

- E2E sidebar selectors (`[data-testid="sidebar"]`, `[data-section-toplevel]`, `[data-folder-name]`, `[data-leaf]`) — `Sidebar.tsx` does not currently emit any of these attributes. The dogfood spec was already targeting them; that mismatch predates this follow-up. Fixing it should be a separate follow-up scoped to "wire dogfood selectors."
- Restoring `projects/{name}/` to the sidebar in some other shape — FR-15 doesn't include it; if the user later wants it, do it as a separate follow-up.
- Touching `final_specs/spec.md` (FR-15 already describes the correct shape; the implementation drifted, the spec did not).
- New unit/system tests. The existing `test_tree_walker.py` already guards FR-3 (two top-level sections) and FR-15 (consumer-walk via `node.children`) at the structural level; the visible-name change ("Projects" → `{type}/{name}/...`) is a name-shape detail not covered by an existing assertion. A targeted assertion ("first-level child of `Projects` has `name` matching a `task_type` enum value, not the literal string `specs`") would belong in a future follow-up that strengthens the regression guard — not bundled here.


---

## 009 — 2026-05-03 16:48:40 — specs-section-clickable-nodes-and-markdown-pins

Summary: Four coupled UX gaps against the current dogfood state.

(a) **Sidebar second section is named "Projects" — should be "Specs".** The user's mental model: top-level is `Claude Settings & Shared Context` + `Specs`; under Specs they see exactly one project, `development/spec_driven/`. Rename the section. Patch FR-3 + FR-15 in `final_specs/spec.md` so the spec stops calling it "Projects".

(b) **Clicking a project node (e.g., `spec_driven/`) should open a project-wide regen UI.** Today the project node is a directory that toggles on click; the master Regenerate panel at `/project/{type}/{name}` (FR-32) is reachable only from the Home-page link added in follow-up 008 or by typing the URL. Make the row click navigate; keep the disclosure caret as a separate toggle button.

(c) **Clicking a stage node (e.g., `interview/`) should open a stage-scoped regen UI.** Today the stage-scoped Regenerate panel only appears in the Reader when the user is viewing *a specific file* under that stage (see `Reader.tsx` line 189–195). The user expects to land on a stage page directly. Add a `/stage/{type}/{name}/{stage}` route and a `StagePage` component that shows the stage-scoped Regenerate panel without requiring a file selection.

(d) **No promotion button on non-QA stages, and the QA pin state never loads.** Two coupled bugs:
- *Loader bug.* `Reader.tsx::extractPinnedIds` matches the regex `<!--\s*pin:([^\s]+)\s*-->`, but `backend/libs/promotions.py::_serialize` writes `<!-- pin source={src} id={id} -->`. The two formats never match — pinned QA items always render as un-pinned even after a successful `POST /api/promote`. Fix the regex to extract the `id=` attribute from the canonical comment shape.
- *Coverage gap.* FR-35 specifies 📌 toggles "next to each pinnable atomic item (Q/A pair, FR-NN / NFR-NN / AC-NN / SYS-NN block, recommendation bullet)". Today the only place a 📌 renders is `QaView` (Q/A pairs). Spec, validation, and findings markdown have no pin UI — even though the backend `Promotions` service already accepts `stage_folder ∈ {interview, findings, final_specs, validation}` (the 4-stage allowlist in `promotions.py:11-13`). Extend the markdown renderer to detect bold-prefix markers (`**FR-NN.**` / `**NFR-NN.**` / `**AC-NN.**` / `**SYS-NN.**` / `**OQ-NN.**`) at the start of paragraphs and list items and inject a 📌 button. Wire it through the existing `POST /api/promote` / `DELETE /api/promote` endpoints.

### (a) — section rename

`tree_walker._projects_section` returns `{name: "Projects", ...}`. Change the literal to `"Specs"`. Walk downstream:

- `final_specs/spec.md` FR-3 currently says: *"Top-level sections: 'Claude Settings & Shared Context' and 'Projects'"*. Patch to "Specs".
- `final_specs/spec.md` FR-15 currently says: *"Tree section names: 'Claude Settings & Shared Context' + 'Projects'. The `Projects/{type}/{name}/` subtree shows per-stage subfolders…"*. Patch literal "Projects" → "Specs" in both sentences.
- `frontend/src/components/Home.tsx` — `discoverProjects` looks for the section by name `"Projects"`. Change to `"Specs"`.
- `backend/tests/unit/test_tree_walker.py::test_root_has_two_top_level_sections` asserts `"Projects" in names`. Update to `"Specs"`.
- The dossier paragraph that retells FR-3 ("Top-level sections: 'Claude Settings & Shared Context' and 'Projects'") is INSIDE the dossier body — leave it alone (dossier captures historical research output, not living spec). Spec is the source of truth.

### (b) — project node navigates

`Sidebar.tsx` row-click handler currently toggles or opens a leaf:

```tsx
onClick={(e) => {
  e.stopPropagation();
  if (isLeaf) onSelect(item.node.path);
  else if (hasChildren) toggle(item.node.path);
}}
```

Change to: if path matches `^specs/[^/]+/[^/]+$` (a project node — exactly two segments after `specs/`), navigate to `/project/{type}/{name}` instead of toggling. Disclosure (▾/▸) becomes a separate `<button>` whose only job is `toggle(path)` — that lets users still expand/collapse without leaving the project page.

### (c) — stage node navigates to a new StagePage

Same pattern: if path matches `^specs/[^/]+/[^/]+/(user_input|interview|findings|final_specs|validation)$`, navigate to `/stage/{type}/{name}/{stage}` instead of toggling.

New route + component:
- `App.tsx`: `<Route path="/stage/:projectType/:projectName/:stage" element={<StagePage />} />`.
- `components/StagePage.tsx`: read `projectType`, `projectName`, `stage` from `useParams`; render `<RegeneratePanel projectType={t} projectName={n} stageId={stage} initiallyOpen />`. (The existing `RegeneratePanel` already supports stage-scoped mode — `stageId` is non-null → it filters down to that one stage's modules.)

Note: `user_input` is not in the promote allowlist but IS a real stage. The new `StagePage` happily renders a regen panel for `user_input` (the Intake stage exists in `DEFAULT_STAGES` / `/api/stages`); pin UI just doesn't apply there.

### (d) — pin loader + markdown 📌

#### Loader bug

```tsx
// Reader.tsx — current
const matches = content.matchAll(/<!--\s*pin:([^\s]+)\s*-->/g);
```

Backend's promoted.md writes `<!-- pin source=qa.md id=R1-funct-q1 -->`. Replace the loader with a regex that extracts `id=<value>`:

```tsx
const matches = content.matchAll(/<!--\s*[Pp][Ii][Nn]\s+([^>]*?)-->/g);
for (const m of matches) {
  const idMatch = /\bid=([^\s>]+)/.exec(m[1]);
  if (idMatch) ids.add(idMatch[1]);
}
```

Mirror of `_PIN_HEADER` + `_ATTR` in `promotions.py` so format drift is symmetric.

#### Markdown pin button injection

Extend `markdown/renderer.tsx` to accept a `pinContext: { projectType, projectName, stageFolder, pinnedIds, onPin, onUnpin } | null` prop. When non-null, override `p` and `li`:

- Walk the React children; if the **first** child is a `<strong>` whose text matches `^(FR|NFR|AC|SYS|OQ)-(\d+\w*)\.?$`, the matched literal (e.g., `FR-1`, `OQ-3`) is the `item_id`.
- Render a `<button class="pin-toggle">📌</button>` next to it, wired to `onPin/onUnpin`. Same a11y contract as `QaView` (`role="switch"`, `aria-checked`, `aria-label`).

`Reader.tsx` builds `pinContext` whenever `projectInfo.stage` is in the 4-stage allowlist (`{interview, findings, final_specs, validation}`) and passes it down. The same `pinnedIds` set already feeds `QaView`; reuse it for non-QA markdown so a single state source covers both.

For the `item_text` that goes into `promoted.md`, the renderer ships the rendered paragraph's source text — for v1, the cheapest correct answer is to look up the matching line in the raw markdown content (Reader already has `file.content`) by scanning for the bolded marker. That keeps the pin body verbatim what the user sees.

### What stays the same

- Backend `Promotions` service — already correct, no changes. Stage allowlist already covers the 4 pinnable stages.
- `RegeneratePanel.tsx` — already supports both project-wide (`stageId={null}`) and stage-scoped (`stageId="interview"`) modes. The new `StagePage` is just a thin wrapper.
- File-API path-sandbox — untouched.
- Q/A pin in `QaView` — untouched aside from picking up the now-correct `pinnedIds` from `Reader.tsx`.

### What MOVES in the spec

- FR-3: section name `"Projects"` → `"Specs"` (literal patch).
- FR-15: section name `"Projects"` → `"Specs"`; `Projects/{type}/{name}/` → `Specs/{type}/{name}/` (two literal patches in the same FR).

No new FR / NFR / AC. The user-visible-name shift is small enough to be a literal find-replace inside two existing FRs; introducing a new FR for "section is named Specs" would balloon the spec without adding semantic content.

### What is INTENTIONALLY out of scope

- E2E sidebar-selector mismatch (`data-testid="sidebar"`, `data-section-toplevel`, etc. — Sidebar.tsx never emits these attributes; SYS-20 / SYS-21 are already failing). Same call as follow-up 008: a separate, scoped follow-up to wire the test selectors.
- Pin support in `dossier.md` "recommendation bullets" — FR-35 lists them, but the bullet shape is heterogeneous (numbered list of angles vs. cross-cutting-insights bullets vs. per-angle highlight bullets) and over-matching is worse than not-matching. Ship FR/NFR/AC/SYS/OQ first; revisit dossier-bullet pinning once the FR/NFR/AC/SYS path is being used.
- The pre-existing `Renderer` casing-import error and the `Sidebar.test.tsx` unused-React error — pre-date this follow-up; same call as 008.
- Reader's stage-scoped Regenerate panel — left as-is. With the new `/stage/...` route, the user has TWO entry points for the stage panel: (i) viewing any file inside that stage, (ii) clicking the stage node in the sidebar. Both render the same component; the duplication is intentional for discoverability.


---

## 010 — 2026-05-06 20:29:46 — parent-level-delete-ai-video

Add parent-level project delete to `spec_driven`, scoped to `task_type=ai_video` only.

### Original wording

> lets add a new functionality to spec_driven, ai_video type only, which is a parent level delete, for example, I could delete a entire project under ai_video on UI, and then it will help me remove all the sub folders, files and content for me

### Abstracted intent

When the user navigates to an ai_video project in the spec_driven sidebar (e.g., `specs/ai_video/wukong_juexing/`), expose a "Delete project" affordance on the ProjectPage that removes the project end-to-end:

1. `specs/ai_video/{project_name}/` — the spec-pipeline trail (intake, interview, findings, final_specs, validation, follow_ups, changelog).
2. `ai_videos/{project_name}/` — the generated output artifacts (character bibles, prompts, publish, etc.).

Both deletions are recursive (`rm -rf`-equivalent). Any sub-folders, files, and content are wiped.

**Scope-limit: ai_video task_type only.** A `task_type=development` project deletion would also wipe `projects/{name}/` (a much larger blast radius — code, tests, build output) and isn't in scope of this follow-up. The endpoint must reject `project_type != "ai_video"` with 400.

### Concrete deltas

**Backend:**

- New `backend/libs/project_deleter.py` module with strict slug validation (regex `^[a-zA-Z0-9_][a-zA-Z0-9_-]*$`), task-type guard, dual-path target computation, and `shutil.rmtree`-equivalent deletion. Refuses if the project doesn't exist (404) or path traversal slips through (404).
- New `DELETE /api/project` endpoint: body `{project_type: "ai_video", project_name: str}`. Returns 200 with `{deleted_paths: [...]}` on success.
- Add `("DELETE", "/api/project")` to `api_security.py` `GUARDED_ROUTES` — confirmation must come from the same Origin/Host as the rest of the webapp.
- Audit event: emit a `project.deleted` line to `events.jsonl` with the project name + paths removed + timestamp.

**Frontend:**

- New `deleteProject` call in `api.ts`.
- "Delete project" button on `ProjectPage.tsx`, gated on `projectType === "ai_video"`. Two-step confirmation:
  1. Click "Delete project" → confirmation dialog showing both paths that will be removed + a "Type the project name to confirm" input.
  2. On confirm: call `DELETE /api/project`, on success navigate to `/` + refresh tree.
- Disable the button on non-ai_video pages (or hide entirely) so a `task_type=development` project page has no surprise destructive option.
- Toast / banner confirming deletion + listing what was removed.

**Security:**

- Slug regex MUST reject `..`, `/`, `\`, leading `.`, drive letters, percent-encoding.
- Origin/Host gate active (added to `GUARDED_ROUTES`).
- Endpoint refuses `project_type != "ai_video"` with 400 — destructive operation must NOT be reachable for development task type until that scope is explicitly added.
- Workspace-relative path computation (no absolute paths in body) — server resolves `specs/ai_video/{slug}/` and `ai_videos/{slug}/` itself.

**Tests:**

- Slug validation unit tests (path traversal, special chars, empty, uppercase, …).
- Origin/Host 403 when delete is sent from foreign origin.
- 400 when `project_type != "ai_video"`.
- 404 when project doesn't exist.
- 200 + confirmed deletion when project exists (use a temp-fixture project).

### Out of scope

- Trash / undo. Deletion is permanent.
- Soft-delete with a `__trash__/` folder.
- Bulk delete (multi-select of projects).
- Development-task delete (different blast radius — would need a separate follow-up).
- Editing the spec_driven sidebar to surface a delete button per node directly (clutters the tree; ProjectPage button is enough).

### Why now

The user has been iterating on `wukong_juexing` as the v1 ai_video project; they'll want to clean it up and start fresh on a different IP without manually `rm -rf`-ing two directories. A UI affordance with confirmation prevents accidental command-line typos and gives a consistent audit trail via `events.jsonl`.


---

## 011 — 2026-05-06 20:42:45 — generic-delete-and-prod-mode-coverage

Two coupled fixes for follow-up 010's parent-level delete:

1. **Bug — 405 in prod mode, validation gap.** User reports `DELETE /api/project` returns 405 in prod mode (`make run-prod`). Root cause: the static-files mount at `/` (with `html=True`) catches DELETE requests for any path that doesn't match a route, and `StaticFiles` returns 405 because it only supports `GET` / `HEAD`. This manifests when the backend is running old code (without the `/api/project` route registered) — but the unit tests in 010 use `serve_static=False`, so they never exercise the route-vs-static-mount interaction. The 405 was never going to be caught by my added tests.
2. **Scope expansion — generic delete.** User wants delete to work for `task_type=development` too, not just `ai_video`. Output-path mapping per task type: `ai_video` → `ai_videos/{name}/`; `development` → `projects/{name}/`.

### Original wording

> when I click delete, it gives me "Delete failed (405): Method Not Allowed", help me find out why this is not captured by validatoin, also make this delete feature a generic feature which means also applies to development project and all projects under spec_driven

### Concrete deltas

**Backend `libs/project_deleter.py`:**

- `ALLOWED_TASK_TYPES_FOR_DELETE`: `{"ai_video", "development"}` (was `{"ai_video"}`).
- New `_TASK_TYPE_TO_OUTPUT_DIR: dict[str, str]` mapping: `{"ai_video": "ai_videos", "development": "projects"}`. `delete()` reads this to compute the output path instead of hardcoding `ai_videos/`.
- Defense-in-depth path-resolution check broadened to admit `specs/` plus all output dirs in the mapping (`{"ai_videos", "projects"}`). Anything not in those two top-level dirs is rejected as `InvalidProjectName`.
- The dangerous-self-delete carve-out: `task_type=development` + `project_name=spec_driven` is **rejected** with a new `SelfDeleteRefused` exception → HTTP 400 — this is the running webapp; deleting it from the UI would self-immolate the process while it's serving the deletion response.

**Backend `libs/api.py`:**

- Add `pd.SelfDeleteRefused` to the exception handler chain → `400 {"detail": {"kind": "self_delete_refused"}}`.
- No other changes (endpoint already takes arbitrary `project_type` and delegates).

**Frontend `components/ProjectPage.tsx`:**

- Remove the `projectType === "ai_video"` gate; the danger zone now renders for any `task_type`.
- Output-path label in the confirm dialog must reflect the actual target dir per task type (`projects/{name}/` for development, `ai_videos/{name}/` for ai_video). Resolved client-side via the same task-type → output-dir mapping.
- Add a special-case warning when the user is on `/project/development/spec_driven` — the delete button is **disabled** and a help text explains "this is the running webapp; deletion not allowed via UI".

**Frontend `types.ts` + `api.ts`:**

- Relax `ProjectDeleteRequest.project_type` from `"ai_video"` literal to `"ai_video" | "development"`.

**Backend test — close the validation gap:**

- New test `test_delete_endpoint_routed_correctly_in_prod_mode` with `serve_static=True` (production-mode client). Verifies `DELETE /api/project` reaches the FastAPI handler (returns 200/400/404 depending on body) and is NOT captured by the static-files mount returning 405. **This test fails if someone removes or shadows the `/api/project` route in the future.** Same shape required for any new state-changing endpoint going forward.
- New parametrized tests for `task_type=development`: synthetic-project full delete (specs/development/{name}/ + projects/{name}/), partial delete (only specs side present), self-delete refused (development/spec_driven → 400 with `self_delete_refused` kind).

**Validation patch — close the rule gap:**

- `agent_refs/validation/development.md` move #1 (multi-mode parity): add a clarifying sub-clause that "any new state-changing endpoint MUST have at least one integration test with `serve_static=True` (or the project's prod-mode equivalent), not just `serve_static=False`. Otherwise the static-files mount can shadow the endpoint in prod and the test suite won't catch it." This is a class-of-failure rule, not a project-specific patch — applies to every development-task project that ships a prod-mode + dev-mode runtime split.
- This is exactly the class of rule promotion that move #1 already exists for (originated from spec_driven-006 and -20260502-clean); appending a sub-clause is surgical, not a rewrite.

### Why the unit tests didn't catch it

`backend/tests/conftest.py::app` fixture: `create_app(serve_static=False)`. Every test using the `client` fixture goes through this — the static mount is never active. So:

- A correctly-registered route → handler runs → 200/400/404. (Tests pass.)
- A route that's accidentally missing or shadowed in prod → no static mount in test mode → FastAPI returns 404 (route not found). (Tests would also pass on the wrong outcome — 404 is the same status the test asserts.)

In production with `serve_static=True`:

- Correctly-registered route → handler runs → 200/400/404. (Works.)
- Route missing or shadowed → static mount catches → 405 for non-GET methods. (Bug surfaces only here.)

The fix is a single regression test that asserts the route is reachable when the static mount is active. It's a 5-line test; the principle should be canonized in `agent_refs/validation/development.md` so future endpoints don't fall into the same gap.

### Scope-discipline note

User's phrase "all projects under spec_driven" is interpreted as "all `task_type`s that the spec_driven webapp manages" → `ai_video` + `development`. NOT as "any path under `projects/spec_driven/`" (which would be the webapp's own source — different beast).

### Out of scope

- Bulk delete (multi-project select).
- Trash/undo.
- Deleting non-canonical task types (anything other than `ai_video` and `development` continues to 400 with `unsupported_task_type`).
- Deleting the running spec_driven webapp itself (refused with `self_delete_refused`).


---

## 012 — 2026-05-09 11:47:28 — landing-page-and-scoped-sidebar

Summary: Add a landing-page project picker to the spec_driven webapp, and scope the sidebar to the picked project.

### Original wording

> in the spec_driven project lets add a landing page, in the landing you get a list of projects first, like devleopment porjects like spec driven or ai video management, or ai_video projects. And once user click one project, he gets redirect to the main page which as the left nav and main view, the left nav will just show this particular project related files + the common files such as claude settings

### Desired behavior

1. **Landing page (`/`).** When the webapp opens at `/`, the user sees ONLY a project picker — no left sidebar, no other chrome. The picker lists every `{task_type}/{task_name}` discovered under `specs/` (e.g. `development/spec_driven`, `development/ai_video_management`, `ai_video/<name>`, …). Each row is a clickable link.
2. **Click → scoped main view.** Clicking a project navigates the user into the existing main layout (left nav + main pane) at `/project/{type}/{name}` (the master Regenerate page introduced by FR-32; that page is the natural project-level entry point and already exists). The chosen project becomes the **active project**.
3. **Sidebar scoped to active project.** Anywhere the sidebar is rendered (i.e. any non-landing route), the **Specs** top-level section MUST be filtered to ONLY the active `{type}/{name}` subtree. The other top-level section, **Claude Settings & Shared Context**, stays unchanged — those files are common to all spec-driven projects.
4. **"Back to projects" link.** The sidebar gets a small "← Back to projects" affordance at the top that returns the user to `/` and clears the active project. (Not a tree node — a sidebar header row, so it doesn't conflict with the keyboard-nav contract on tree items.)

### State surface

`activeProject` is a string of the form `"{type}/{name}"` persisted in `localStorage` under the key `spec_driven.active_project.v1`. It is:

- **Set** when the user clicks a project on the landing page.
- **Set/refreshed** when the user navigates to any URL that carries `{type}/{name}` (the `/project/:projectType/:projectName`, `/stage/:projectType/:projectName/:stage`, and `/file/specs/{type}/{name}/...` routes). This guarantees deep-link / bookmarked URLs continue to "just work" — the URL is the source of truth, the localStorage entry is a recovery cache for routes (`/file/CLAUDE.md`, `/file/.claude/...`) that do not name a project.
- **Cleared** by the "Back to projects" link.

If `activeProject` is unset AND the current URL has no project context (e.g. someone deep-links to `/file/CLAUDE.md` with a fresh browser), the sidebar still renders, but the Specs section is empty (still shows Claude Settings & Shared Context). The user can hit "Back to projects" to pick one.

### Why `/project/{type}/{name}` as the click target

That route already exists (FR-32) and renders the master Regenerate panel — a useful project-level home. Adding a separate "project home view" with no purpose beyond a welcome screen would be needless surface; the existing page is exactly what a user lands on next. If we later decide a project home should show something else (project README, last-edited file, etc.), that's a future follow-up.

### Concrete deltas

#### Spec — `final_specs/spec.md`

- **FR-15 amend.** Append: "When an active project is set (see FR-42), the Specs section is filtered to that single `{type}/{name}` subtree only — every other project under `specs/` is hidden from the sidebar. The Claude Settings & Shared Context section is unchanged in either mode."
- **New FR-42 — Landing project picker.** Route `/` renders a project picker WITHOUT the sidebar (full-width main pane). Picker lists every `{type, name}` pair discovered from the tree's "Specs" section's first two levels. Clicking a row sets `activeProject = "{type}/{name}"` (in `localStorage`, key `spec_driven.active_project.v1`) and navigates to `/project/{type}/{name}`. The sidebar's "Back to projects" link clears `activeProject` and navigates to `/`. Active-project state is also re-derived from the URL whenever a project-scoped route is loaded directly (deep-link / bookmark resilience).
- **FR-15 / Home overlap cleanup.** The previous Home (`/`) auto-rendered both the picker AND the sidebar. The picker is now the *only* thing on `/`; the sidebar mounts on every non-landing route. The "Build regen prompt for the whole project" copy on the picker rows is dropped — the click target is now the project page itself, no longer a separate "build prompt" link.

No new ACs are added in this surgical patch. The existing AC-3 (recursive `children` shape from `/api/tree`) and AC-26 (sidebar structural sanity) still hold; the filtering happens client-side and does not change the wire shape.

#### Frontend — `projects/spec_driven/frontend/src/`

- **New module `lib/activeProject.ts`.** Wraps `TypedLocalStorage<string | null>` with the key `spec_driven.active_project.v1`; exports `read()`, `write(value: string | null)`, `clear()`, and `parse(raw: string | null) -> {type, name} | null`. Fallback is `null`.
- **`App.tsx`.** Reads activeProject from localStorage on mount; tracks it in state. On every route change, syncs from URL params (`/project/:type/:name`, `/stage/:type/:name/:stage`, `/file/specs/{type}/{name}/...`). Layout split: at `/`, render `<ProjectPicker tree={tree} onPick={(p) => { setActive(p); navigate(`/project/${p.type}/${p.name}`); }}/>` inside `<main className="picker-pane">` — no `<Sidebar>`, no `.app-root` two-column grid. On any non-landing route, render `.app-root` two-column grid as before, but pass `activeProject` to `<Sidebar>` so it filters the tree.
- **`components/Sidebar.tsx`.** Receives `activeProject: {type, name} | null` prop. Before walking, derives a `filteredTree` whose Specs section's children are pruned to only the active project's `{type}` node containing only the active project's `{name}` node (with the rest of that subtree intact). When `activeProject` is null, the Specs section's children are an empty list. Adds a header row above the tree: a `<button>` "← Back to projects" that calls `onBackToProjects()` (passed from App.tsx) — clears activeProject, navigates to `/`. The button is NOT a treeitem; it lives outside `[role="tree"]` so the keyboard-nav contract on the tree is preserved.
- **`components/Home.tsx` → repurposed as `components/ProjectPicker.tsx`.** Renames the file (or keeps the file and renames the export — a one-line change in `App.tsx`'s import). Renders a clean centered list of projects (no "Build regen prompt" sub-text, no "{N} top-level sections loaded" fallback — the picker is now a primary surface, not a secondary one).
- **`styles.css`.** New `.picker-pane` rule for the landing layout (full-width container, centered content, no grid). New `.sidebar-back` rule for the "Back to projects" button (sits above `.tree`, same light theme as the rest of the sidebar). Existing `.app-root` `grid-template-columns: 280px 1fr` rule is unchanged for non-landing routes.

#### Backend

No changes. The filtering is purely client-side; the wire shape from `/api/tree` is unchanged. Note: the backend tree-walker still walks every project — that's correct, because the Claude Settings section is shared across projects and the picker page also needs the full list.

### Out of scope

- A separate "project home" view distinct from `/project/{type}/{name}` — current design reuses the existing master Regenerate page as the entry point. If a user wants a different welcome screen, that's a future follow-up.
- Filtering the **Claude Settings & Shared Context** section by project — those files (`CLAUDE.md`, `.claude/agent_refs/**/*.md`, `.claude/skills/**/SKILL.md`) are intentionally cross-project and stay visible regardless of the active project.
- Any change to the path-sandbox in the file API — `/api/file?path=...` continues to admit any path under `EXPOSED_TREE`. Sidebar visibility is a UX concern, not a security boundary.
- Server-side persistence of `activeProject` — per-tab `localStorage` is sufficient (mirrors the autonomous-mode toggle precedent set by FR-34).
- New e2e or unit tests — the existing `test_tree_walker.py` consumer-walk test still passes (wire shape unchanged); a Playwright scenario for the picker → scoped-sidebar flow would be a useful future addition but is not bundled here to keep this surgical.
- Renaming the `/project/{type}/{name}` route to something more "home-like" — keep stable URLs.


---

## 013 — 2026-05-09 12:01:57 — collapsible-top-sections

Summary: Make the sidebar's top-level sections (specifically **Claude Settings & Shared Context**, but for symmetry also **Specs**) collapsible.

### Original wording

> claude settings and shared context should be collapsable on the left nav

### Current behavior

`Sidebar.tsx::flat` hardcodes `const isOpen = depth === 0 ? true : expanded[node.path] === true;` — top-level sections are always rendered open and have no working disclosure toggle. The user wants to fold the **Claude Settings & Shared Context** section away when they're focused on the active project's pipeline files.

### Desired behavior

- Both top-level sections render with a working disclosure caret (▾/▸) and respond to clicks + Enter/Space toggling.
- Default state on first load: **expanded** (no behavior regression for users who never click the caret).
- Toggle state is held in component-local React state (the existing `expanded: Record<string, boolean>`); no `localStorage` persistence in v1 — collapse is a per-tab convenience, not a setting.
- Keyboard contract (FR-18) preserved: ArrowRight expands a collapsed section, ArrowLeft collapses an expanded section, Enter/Space toggles.

### Implementation note — empty-path sections

`tree_walker.py` emits both top-level sections with `path: ""`, so the existing `expanded[node.path]` keying would collide on the empty string and the existing `data-path=""` would make `focusByPath` ambiguous (querySelector returns only the first). Surgical fix: introduce a `nodeKey(node)` helper that returns `node.path || \`section:${node.name}\`` and use it everywhere the sidebar keys expansion or DOM-targets a node (`data-path`, `expanded` map, `toggle()` arg, `focusByPath` arg). Real file/dir paths still resolve to `node.path` exactly as before — the helper is a no-op for non-empty paths, so deep-link auto-expansion (`useEffect` walking `currentPath` segments) is unaffected.

The pre-seed `useEffect` that default-expands every interior node on tree (re)load also walks sections (their `nodeKey` becomes `section:Claude Settings & Shared Context` and `section:Specs`), seeding them as `true`. Toggling a section flips its key to `false`; toggling again removes the override and the next load re-seeds back to `true`. Behavior is consistent.

### Concrete deltas

#### Spec — `final_specs/spec.md`

- **FR-15 amend.** Append: "Both top-level sections (**Claude Settings & Shared Context** and **Specs**) are collapsible — clicking the disclosure caret or pressing Enter/Space on the section row toggles its open/closed state. Default on first render: expanded. Collapse state is component-local React state (no `localStorage` persistence in v1)."

#### Frontend — `projects/spec_driven/frontend/src/components/Sidebar.tsx`

- New `nodeKey(node: TreeNode): string` helper returning `node.path || \`section:${node.name}\``.
- `flat` walker drops the `depth === 0 ? true : …` special case and uses `expanded[nodeKey(node)] === true` uniformly.
- Pre-seed `useEffect` walks sections too (it already returns early for files; the existing `if (node.path)` early-out is replaced with the unified `nodeKey()` so empty-path sections get keys).
- `data-path={nodeKey(item.node)}` on the treeitem (was `item.node.path`).
- `toggle(nodeKey(item.node))` in the click and keyboard handlers (was `item.node.path`).
- `focusByPath` continues to take a string; callers pass `nodeKey(node)` instead of `node.path`. The selector still works because `data-path` mirrors the same key.
- `currentPath === item.node.path` (active-state highlight) is unchanged — sections never match a file URL, so they never light up active.

No CSS changes needed — the existing `.tree-item.tree-branch` + `.tree-disclosure` rules already render the section row with a working caret; the rule only didn't fire because of the hardcoded `isOpen=true`.

#### No backend changes

`tree_walker.py` continues to emit `path: ""` on top-level sections — making it emit unique synthetic paths would be a larger schema change and isn't needed: the frontend keying handles the collision locally.

#### No new tests

`test/Sidebar.test.tsx` (3 cases) renders the sidebar without inspecting the open/closed state of top-level sections; assertions on leaf-name visibility continue to pass since the default state is expanded.

### Out of scope

- `localStorage` persistence of collapse state — defer; a per-tab convenience suffices for v1.
- A "collapse all" / "expand all" affordance — not requested.
- Animating the collapse — not requested; hard cut is consistent with the existing per-directory toggle.
- Renaming the sections — kept as "Claude Settings & Shared Context" and "Specs".


---

## 014 — 2026-05-13 12:00:00 — apps-libs-ddd-cqrs-layout

Adopt the solution-layout + DDD + CQRS conventions established in `.claude/agent_refs/project/development.md` (rules §1–6).

### Required structural changes

1. **Top-level reshape** of `projects/spec_driven/` to:
   - `apps/api/` (was `backend/`) — thin FastAPI wrapper. Contains `main.py`, `container.py`, `routes/`. No business logic.
   - `apps/ui/` (was `frontend/`) — React app, native structure preserved.
   - `libs/` — exactly four subfolders: `infrastructure/`, `domain/`, `application/`, `common/`.
   - `tests/` at solution root mirroring the apps/+libs/ tree.
   - `pyproject.toml`, `requirements.txt`, `Makefile`, `README.md` at solution root.

2. **`libs/` layering and dependency arrows** per `development.md` §1: infrastructure→common only; domain→common only; application→all three; common→none. App code only ever imports from `application` and `common`.

3. **DDD inside `libs/domain/`** per §2: rich entities, frozen value objects, aggregate roots, named domain errors (no raw `ValueError`), domain events when state changes warrant publication, repository protocols owned by domain.

4. **CQRS in `libs/infrastructure/` + `libs/application/`** per §3: every operation is a `__query.py`/`__command.py` pair; readers/writers split; DAO/Entity/QDto/CDto have distinct types; mapping concentrated in `__mapper.py` files in the application layer.

5. **`__` filename + classname suffix** per §4 across every layer.

6. **`dependency_injector`** per §5: introduce `apps/api/container.py`, wire it from `apps/api/main.py`, refactor FastAPI handlers to receive Queries/Commands via `@inject`.

### Concrete file moves (initial mapping)

- `backend/main.py` → `apps/api/main.py` (thinner: builds container, mounts routes)
- `backend/libs/api.py` → split into `apps/api/routes/*.py` (transport only) + `libs/application/*` (handlers)
- `backend/libs/api_security.py` → `libs/infrastructure/origin_host__middleware.py`
- `backend/libs/file_reader.py` → `libs/infrastructure/file__reader.py`, with the DAO extracted to `libs/infrastructure/file__dao.py`; a corresponding `libs/application/read_file__query.py` + `read_file__qdto.py` + `file__mapper.py`
- `backend/libs/file_writer.py` → `libs/infrastructure/file__writer.py` + `libs/application/write_file__command.py` + `write_file__cdto.py`
- `backend/libs/exposed_tree.py`, `safe_resolve.py`, `repo_root.py` → `libs/common/` (no domain content; pure utilities + config)
- `backend/libs/promotions.py` → split: `libs/domain/promotion__entity.py` + `libs/domain/promotion__error.py` + `libs/infrastructure/promotion__reader.py` + `promotion__writer.py` + `libs/application/add_promotion__command.py` + `remove_promotion__command.py` + `promotion__cdto.py` + `promotion__mapper.py`
- `backend/libs/regen_prompt.py` → `libs/application/build_regen_prompt__query.py` + `regen_prompt__qdto.py`; the file-reading bits used to assemble the prompt live in infrastructure
- `backend/libs/project_deleter.py` → `libs/application/delete_project__command.py` + `libs/infrastructure/project_directory__writer.py` (destructive infra op) + `delete_project__cdto.py`; domain error `ProjectDeletionError` in `libs/domain/`
- `backend/libs/tree_walker.py` → `libs/infrastructure/tree__reader.py` + `libs/application/get_tree__query.py` + `tree__qdto.py`
- `backend/libs/stages.py` → `libs/common/stages.py` (pure enum + payload constants)

### Out of scope

- API contract changes (HTTP routes, request/response JSON shapes stay byte-identical to v1; only the internal organization changes).
- Frontend code restructure (apps/ui/ keeps its existing structure).
- Test rewrites beyond import-path updates.


---

## 015 — 2026-05-17 18:00:24 — evolved-libs-layout-standard

Adopt the **evolved** project-output standard that `ai_video_management` has been progressively pulling into `.claude/agent_refs/project/development.md` (and the parallel `CLAUDE.md § Project rules` bullets) via follow-ups 056 / 060 / 061 / 065 / 068. Follow-up 014 already moved `spec_driven` onto `apps/` + `libs/{infrastructure,domain,application,common}/` with `__suffix` naming, DDD inside `libs/domain/`, CQRS across infrastructure + application, and `dependency_injector` wiring. This follow-up brings `spec_driven` the rest of the way — same standard, same project type (`development`), no carve-outs.

### What the evolved standard adds beyond follow-up 014

All five rules are already canonical in `.claude/agent_refs/project/development.md` §1 — this follow-up makes them load-bearing for `spec_driven` too, with concrete gap notes for the current code.

#### 1. Per-role sub-bucketing within each layer (was: flat layer folders)

Each layer is broken out by role into named subfolders. Empty folders for canonical roles are allowed and document the convention. `common/` stays flat.

| Layer | Required sub-buckets |
|---|---|
| `libs/infrastructure/` | `readers/`, `writers/`, `clients/`, `daos/`, `middleware/`, `errors/` |
| `libs/domain/` | `entities/`, `value_objects/`, `errors/`, `repositories/` |
| `libs/application/` | `queries/`, `commands/`, `dtos/`, `mappers/` |

#### 2. One file per aggregate per role: `{aggregate}__{role}.py`

The operation name lives on the method, not on the class or the filename. So:

- `libs/application/commands/add_promotion__command.py` (per-operation FILE) becomes `libs/application/commands/promotion__command.py` containing a single `PromotionCommand` class with methods `add(...)` and `remove(...)`. Old: `AddPromotionCommand.execute()` + `RemovePromotionCommand.execute()`. New: `PromotionCommand.add(...)` + `PromotionCommand.remove(...)`.
- `libs/application/queries/build_regen_prompt__query.py`, `get_stages__query.py`, `get_tree__query.py`, `read_file__query.py` collapse to one-per-aggregate where the aggregates align (`regen_prompt__query.py` keeps its own; `stages__query.py`, `tree__query.py`, `file__query.py`). Multi-operation aggregates (e.g., a future `file__query.py` reading metadata + content) get one method per operation.
- `libs/application/commands/delete_project__command.py` + `write_file__command.py` + the two promotion commands become `project__command.py`, `file__command.py`, `promotion__command.py` respectively.

#### 3. DTOs consolidated: one `dtos/{aggregate}__dto.py` per aggregate, multi-class allowed

The current split across `*__qdto.py` + `*__cdto.py` collapses into a single per-aggregate dtos file (`promotion__dto.py`, `regen_prompt__dto.py`, `read_file__dto.py` → `file__dto.py`, `write_file__dto.py` → folded into `file__dto.py`, `delete_project__cdto.py` → `project__dto.py`, `tree__qdto.py` → `tree__dto.py`). The `Qdto`/`Cdto` class-name suffix disambiguates.

#### 4. Routes split per aggregate

`apps/api/routes/` becomes a package with one file per aggregate (`file__route.py`, `tree__route.py`, `stages__route.py`, `regen_prompt__route.py`, `promotion__route.py`, `project__route.py`) each owning its own `APIRouter()`. `apps/api/routes/__init__.py` exposes a combined `router` that `apps/api/app_factory.py` mounts. The same one-Query-or-Command-per-handler rule applies — handler bodies stay thin.

#### 5. SRP — one concern per file

- **Exception classes never live in writer/reader files.** They move to `libs/infrastructure/errors/{aggregate}__error.py` (NEW sub-bucket — mirrors `libs/domain/errors/`). Concrete extractions for spec_driven:
  - `file__writer.py` exceptions (`OutsideSandbox`, `UnsupportedExtension`, `FileTooLarge`, `InvalidBodyEncoding`, `MissingIfUnmodifiedSince`, `StaleWrite` — any defined inline) → `libs/infrastructure/errors/file__error.py`.
  - `file__reader.py` exceptions (`OutsideSandbox`, `UnsupportedExtension`, `FileTooLarge` — deduped at the file level alongside writer's variants) → same `file__error.py`.
  - `promotion__writer.py` / `promotion__reader.py` exceptions → `promotion__error.py`.
  - `project_directory__writer.py` exceptions (`SelfDeleteRefused`, slug-validation errors) → `project__error.py`.
  - `tree__reader.py` exceptions → `tree__error.py`.
  - `audit__writer.py` exceptions → `audit__error.py`.
  - The writer/reader re-exports its own exceptions for back-compat (`from libs.infrastructure.errors.{aggregate}__error import (...) # noqa: F401`).
- **DAO dataclasses never live in writer/reader files.** Any frozen dataclass mirroring external schema (e.g., a `TreeNodeDAO`, `FileStatDAO`) goes in `libs/infrastructure/daos/{aggregate}__dao.py`.
- **DTOs never live in command/query files** (already enforced via the consolidated `dtos/` sub-bucket above).
- **Pydantic request bodies never live in command/query files.** `ProjectDeleteBody` (currently in `routes` or `commands`) and any sibling Pydantic models stay with their route handler at `apps/api/routes/{aggregate}__route.py` — they're a transport-layer shape, not application-layer.

#### 6. File-size guideline (informational, surfaces at stage 5)

Prefer `< 100 lines`. Past that, split by sub-concern using the layer's role taxonomy. Aggregates with genuinely complex logic may legitimately exceed the guideline; > 1000 lines without a clear sub-concern boundary is a stage-5 `warning`. Spec_driven currently has no flagged files (most modules are well under the guideline already); the rule is in place for future drift.

### Required spec / validation patches

1. `final_specs/spec.md` — replace the follow-up-014 amendment block at the top with a stacked block covering 014 + 015, restating the path remap AND adding the per-role-sub-bucket + one-file-per-aggregate + one-class-per-Q/C-file + SRP + routes-split rules. NFR-4 amended to point at `libs/{infrastructure,domain,application,common}/` instead of the legacy `backend/libs/`.
2. `validation/strategy.md` — append to the existing follow-up-014 amendment block: two new stage-5 checks land via this follow-up (mirroring `agent_refs/validation/development.md`):
   - **Sub-bucket presence check** — each non-empty layer MUST have its files inside the canonical role sub-folders for its layer. A file at `libs/application/build_regen_prompt__query.py` (flat) is a stage-5 `blocker`; the fix is to move it to `libs/application/queries/regen_prompt__query.py`.
   - **SRP grep** — `^class \w+\(Exception\):` in any file under `libs/infrastructure/{readers,writers,clients,middleware}/` is a stage-5 `blocker`. The fix is to move the class to `libs/infrastructure/errors/{aggregate}__error.py`.
3. `user_input/revised_prompt.md` — `Last regenerated` header bumped; existing 014 prose for "Stack" and "Layout" sections amended to call out the role sub-buckets and the one-file-per-aggregate rule.
4. `changelog.md` — append the standard entry.

### Out of scope

- API contract changes (HTTP routes, request/response JSON shapes stay byte-identical). External behavior unchanged.
- Frontend (`apps/ui/`) restructure. DDD layering does NOT apply to UI code.
- Test rewrites beyond import-path updates after the file moves land.
- Removing the re-exports from writer/reader files (mechanical follow-up if/when commands switch to import directly from `errors/`).
- Validation strategy file-by-file rewrites (only the amendment block + the two new checks are added; per-level files stay as-is for v1 until their pinned content needs touching).
- Actually executing the code moves under `projects/spec_driven/`. That's a stage-6 regen, not a follow-up patch — this follow-up persists intent only.

### Acceptance trigger

After a future stage-6 regen of `projects/spec_driven/`:

- `find projects/spec_driven/libs/infrastructure -maxdepth 1 -type d` lists at minimum `readers/`, `writers/`, `errors/`, `middleware/` (others may be empty).
- `find projects/spec_driven/libs/application -maxdepth 1 -type d` lists `queries/`, `commands/`, `dtos/`, `mappers/`.
- `find projects/spec_driven/libs/domain -maxdepth 1 -type d` lists `entities/`, `value_objects/`, `errors/`, `repositories/`.
- No file under `libs/infrastructure/{readers,writers,clients,middleware}/` matches `^class \w+\(Exception\):` (use `grep -r`).
- `apps/api/routes/` is a package with `__init__.py` + per-aggregate `*__route.py` files, each exposing its own `APIRouter()`; `app_factory.py` mounts the combined `router` from the package.
- Per-aggregate command/query classes have ONE class per file with method-per-operation (`PromotionCommand.add(...)` + `.remove(...)`, not `AddPromotionCommand.execute()`).
- HTTP routes + JSON shapes byte-identical to pre-regen baseline; existing pytest + vitest + Playwright suites pass with only import-path updates.

# Follow-ups 2026-06

<!-- Consolidated monthly log. New follow-ups APPEND a `## NNN` section
     below; a new file starts only when the month rolls over. -->


---

## 016 — 2026-06-13 00:00:00 — prompt-lab-section

> target_stage: 6
> target_artifacts:
>   - final_specs/spec.md
>   - projects/spec_driven/libs/common/safe_resolve.py
>   - projects/spec_driven/libs/common/exposed_tree.py
>   - projects/spec_driven/apps/api/routes.py
>   - projects/spec_driven/apps/ui/src/components/PromptLabPage.tsx
> severity: medium

Add a **Prompt Lab** section to the `spec_driven` webapp surfacing the repo-root `prompt_lab/` library (category subfolders, each holding independent task `.md` files), with overview + simple CRUD + prompt highlighting and source/expected-result links.

### Abstracted instruction

The repo root has a `prompt_lab/` folder: a personal library of copy-paste, autonomous "Ralph-loop" AI build prompts, organized as `prompt_lab/{category}/{task}.md`. Surface it as a first-class section of the `spec_driven` webapp.

Requirements:

1. **New "Prompt Lab" section / page.** Reachable from the landing page (a Prompt Lab entry alongside the project picker) at route `/prompt-lab`. It does NOT depend on an active spec project — `prompt_lab/` is its own top-level surface.

2. **Overview of all md info.** The page lists every `prompt_lab/**/*.md`, grouped by category, as cards. Each card shows the parsed metadata: title, the `Stack / Est / Output` line, the **Source** link, the **Expected result** link/image, and a preview of the copy-paste prompt. Clicking a card opens the file.

3. **Simple CRUD.**
   - Create: a "New prompt" action that creates a new `.md` under a chosen (existing or new) category.
   - Read: open a file in the existing reader.
   - Update: edit + save through the existing file editor.
   - Delete: a delete action per md (with confirmation).

4. **Prompt highlighted in read mode, click to edit.** When viewing a `prompt_lab/` md, the copy-paste prompt code block renders **highlighted** (visually emphasized as the primary artifact) and is **clickable** — clicking it switches the file into edit mode.

5. **Source + expected-result links (md AND UI).** Every task `.md` carries a parseable `**Source:**` link (original inspiration) and an `**Expected result:**` link/image (a representative reference of what the prompt should produce). Both are surfaced in the Prompt Lab UI.

### Backend shape

- Extend the path sandbox (`safe_resolve` allowed top-level + `exposed_tree.is_inside`) to admit `prompt_lab/` so the existing `GET/PUT /api/file` serve read + update + create-in-existing-category for `prompt_lab/*.md`.
- `GET /api/prompt-lab` — overview: categories → entries with parsed `{path, name, title, meta, source, expected, prompt}`.
- `POST /api/prompt-lab/file` — create a new md (ensures the category dir; refuses overwrite).
- `DELETE /api/prompt-lab/file` — delete a single md, scoped to `prompt_lab/`.
- The generic `DELETE /api/file` stays 405; deletion of `specs/`/`projects/` files is NOT opened up. Deletion is `prompt_lab/`-scoped only.

### Notes / judgment calls

- `prompt_lab/` is a personal scratch library outside the spec-driven `specs/`/`projects/`/`ai_videos/` surfaces; this follow-up gives the webapp read/write access to it as a new sandbox root, parallel to (not under) the Specs section.
- Routes are added to the existing single `apps/api/routes.py` to match the current code's organization (the per-aggregate `routes/` split from follow-ups 014/015 is a future stage-6 regen, not yet applied to the live code).


---

## 017 — 2026-06-14 00:00:00 — prompt-lab-nav-main-layout

> target_stage: 6
> target_artifacts:
>   - final_specs/spec.md
>   - projects/spec_driven/apps/ui/src/components/PromptLabPage.tsx
> severity: low

Restructure the Prompt Lab page (FR-43) from a full-width tile/card grid into the app's standard **left-nav + main-section** layout, matching the `ai_video_management` webapp's `Sidebar` + `main-pane` pattern.

### Abstracted instruction

The Prompt Lab overview at `/prompt-lab` currently renders categories as a grid of cards. Replace that with a two-column `app-root` layout:

- **Left nav (`.sidebar`).** A "← Home" back link, a "Prompt Lab" title with a "+ New" button, then the library as a navigable list: each category is a header, each task is a clickable item. The selected item is highlighted.
- **Main section (`.main-pane`).** Shows the selected task's detail: title, the `Stack / Est / Output` meta, the Source + Expected-result links, and the copy-paste prompt rendered in the highlighted, click-to-edit block (clicking opens the file in the reader for editing), plus Copy / Open-in-reader / Delete actions. The New-prompt form renders here when "+ New" is active. Empty state prompts the user to pick a task.

Selection is page-local state (no per-item route needed); "Open / edit" and clicking the prompt block still navigate to `/file/{path}` so the existing reader (with prompt highlight + click-to-edit) handles editing.


---

## 018 — 2026-06-14 01:00:00 — prompt-copy-button-and-3section

> target_stage: 6
> target_artifacts:
>   - final_specs/spec.md
>   - projects/spec_driven/apps/ui/src/markdown/renderer.tsx
>   - projects/spec_driven/apps/ui/src/components/PromptLabPage.tsx
> severity: low

Two Prompt Lab refinements (FR-43): a one-click **Copy** button on the highlighted prompt block, and a fixed **3-section** authoring structure for task files (reflected in the new-file template).

### Abstracted instruction

1. **One-click copy.** The highlighted copy-paste prompt block (reader view + Prompt Lab detail) gets a **Copy** button that copies the prompt text to the clipboard. It must `stopPropagation` so copying does not also trigger the block's click-to-edit. (The Prompt Lab detail pane already had a "Copy prompt" button; the reader's prompt block now gets one too.)

2. **Fixed 3-section task structure.** Every `prompt_lab/` task `.md` follows a consistent order after the title + `Stack/Est/Output` meta line:
   - **✨ 1. Expectation — what you'll get** — after running the prompt, what happens, the impressive result, and the wow / innovation angle.
   - **▶️ 2. How to run** — how to run it (copy-paste-and-walk-away) + prerequisites.
   - **🔗 3. Source & references** — the `**Source:**` and `**Expected result:**` links.
   Then the `## 📋 COPY-PASTE PROMPT` block. The webapp's new-prompt template (`PromptLabPage.fileTemplate`) seeds new files with this structure. The overview parser is unchanged (it still keys on the `**Stack:**` / `**Source:**` / `**Expected result:**` lines and the first fenced block).

### Notes

- The 21 existing library files were restructured into the 3-section format (content-only edits under `prompt_lab/`; the prompt blocks + metadata were preserved verbatim so the parser output is unchanged).


---

## 019 — 2026-06-14 02:00:00 — prompt-lab-inline-edit

> target_stage: 6
> target_artifacts:
>   - final_specs/spec.md
>   - projects/spec_driven/apps/ui/src/components/PromptLabPage.tsx
> severity: medium

Bug fix (FR-43): opening/editing a Prompt Lab task must stay **inside** the Prompt Lab page (its own category nav + main pane), not navigate to the global `/file/{path}` route — which renders the spec project's sidebar and a mismatched layout.

### Symptom

From `/prompt-lab`, clicking the prompt block ("click to edit") or "Open / edit" called `navigate('/file/prompt_lab/...')`. That route is served by the app's main layout (spec `Sidebar` + `Reader`), so the left nav and main pane switched to the unrelated Specs file-tree context — "totally wrong" nav + main.

### Fix

The Prompt Lab page now views and edits the selected task **inline** in its own `.main-pane`, keeping the category nav fixed:

- Selecting a task fetches its full content (`GET /api/file`) and renders it with the existing `Renderer` (so the highlighted prompt block + Copy button + click-to-edit are preserved).
- A small detail toolbar offers ✎ Edit and Delete. ✎ Edit (and clicking the prompt block) swaps the rendered view for the existing `Editor` component, saving via `PUT /api/file` with the same `If-Unmodified-Since` concurrency guard and 409 conflict handling as the reader.
- Creating a new prompt selects it and opens the inline editor — no navigation.

No navigation to `/file/...` happens from the Prompt Lab page anymore. (The global `/file/prompt_lab/...` route still works for direct deep-links and keeps its "← Prompt Lab" back button.)


---

## 020 — 2026-06-14 06:00:00 — prompt-lab-autonomous-execute

> target_stage: 6
> target_artifacts:
>   - final_specs/spec.md
>   - projects/spec_driven/libs/infrastructure/prompt_lab__executor.py
>   - projects/spec_driven/apps/ui/src/components/PromptLabPage.tsx
> severity: high

Make each Prompt Lab item its own workspace folder, and add an **Execute** button that spawns a fully-autonomous headless `claude` session which runs the item's prompt, auto-decides anything it's asked, logs those decisions, and surfaces status / decisions / output / generated files on the UI.

### Abstracted instruction

1. **Per-item workspace folders.** Each item is now `prompt_lab/{category}/{task}/` containing `prompt.md` (the instruction). Execution artifacts live beside it: `status.json`, `output.txt`, and a `workspace/` (the session's cwd, where it builds and writes `decisions.jsonl`). The overview parser walks `{category}/*/prompt.md`; create makes `{cat}/{slug}/prompt.md`; delete removes the whole item folder.

2. **Execute → autonomous headless session.** A ▶ Execute button on the item spawns `claude --print --permission-mode bypassPermissions` as a background process with cwd = the item's `workspace/`, fed (via stdin) the item's copy-paste prompt prefixed with a `# EXECUTION MODE: AUTONOMOUS` header + an autonomy contract: never wait for input; for any choice answer with the most sensible default; log every decision as one JSON line (`{ts, question, decision, why}`) to `decisions.jsonl`; build to completion. Fully autonomous — no human input.

3. **Run portal.** The decisions made, live session output, run status (running/succeeded/failed/stopped), and the list of generated files are all visible on the Prompt Lab UI (polled while running). A ⏹ Stop button kills an in-progress run.

### Backend shape

- `POST /api/prompt-lab/execute {path}` — start a run (409 if one is already running; 503 if the `claude` CLI isn't available).
- `GET /api/prompt-lab/run?path=...` — `{state, run_id, started_at, ended_at, exit_code, output, decisions[], files[]}`.
- `POST /api/prompt-lab/stop {path}` — best-effort kill.
- New `PromptLabExecutor` (infrastructure) owns spawning + run state; pid-liveness reconciles stale "running" status. Scoped strictly to `prompt_lab/` paths.

### Notes / risk

- This lets the webapp launch a real coding agent with bypassed permissions inside the item's workspace. Acceptable because it's confined to that folder and the user explicitly opted in. It depends on a locally-installed, authenticated `claude` CLI (verified present).
- Verified end-to-end: a trivial item ran autonomously, logged a decision, produced the expected file, and reported `succeeded` (exit 0).

---

## 021 — 2026-12-29 21:20:23 — one-current-workflow

> severity: high

### 指令

还有检查下有没有repo里滞留的legacy流程instruction或者两套冲突的规则，单个剧specific的不算，我说的是全局工作流还有全局体系的，有的话把legacy的东西删干净，不用担心break 任何legacy的剧，他们本来就要被处理的。

### 摘要

全局清理延伸到软件工具生成的提示。按当前 AGENTS 与 CONVENTIONS 选择要更新的范围，移除先删后写、指定团队和前端备用流程表。软件界面不给创作项目生成开发流程。
