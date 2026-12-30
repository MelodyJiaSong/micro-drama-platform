# 管理应用安全验证

依据[应用规格](../final_specs/spec.md)验证 [API](../../../../projects/ai_video_management/apps/api/)、[路径范围](../../../../projects/ai_video_management/libs/common/exposed_roots.py)、[来源策略](../../../../projects/ai_video_management/libs/common/origin.py)和前端。以下表列出检查目标。报告将已执行的自动化、人工核对、未覆盖和已知偏差分别列出。所有变更操作都限定在临时目录。

## SEC-ORIGIN-HOST — Origin / Host gate (FR-11, FR-3)

检查 `libs.common.origin.is_guarded` 覆盖的全部请求，即除 GET、HEAD、OPTIONS 外的请求。逐条枚举写入路由，确认缺少来源、外部来源、错误端口及伪造 Host 被拒绝且无副作用。合法来源仍需接受各项业务校验。

下表使用默认端口 8766。调整 `BACKEND_PORT` 时按实际绑定端口验证，开发代理仅改写来自该开发站的合法来源。分别记录直连后端和经开发代理的结果。

| Id | Endpoint(s) | Attack scenario | Pass condition | Severity |
|---|---|---|---|---|
| SEC-ORIGIN-HOST-01 | 全部写入路由 | No `Origin` header at all | 403 on every endpoint | critical |
| SEC-ORIGIN-HOST-02 | 全部写入路由 | `Origin: http://evil.example.com` + `Host: 127.0.0.1:8766` | 403 | critical |
| SEC-ORIGIN-HOST-03 | 全部写入路由 | `Origin: http://127.0.0.1:8766` + `Host: evil.com` | 403 | critical |
| SEC-ORIGIN-HOST-04 | 全部写入路由 | `Origin: http://127.0.0.1:9999` (wrong port) + `Host: 127.0.0.1:8766` | 403 | critical |
| SEC-ORIGIN-HOST-05 | 全部写入路由 | `Origin: http://127.0.0.1:8765` + `Host: 127.0.0.1:8765` (spec_driven port — foreign for this app) | 403 | critical |
| SEC-ORIGIN-HOST-06 | 全部写入路由 | `Origin: http://[::1]:8766` + `Host: [::1]:8766` (IPv6 loopback — backend bound IPv4 only per FR-3) | 403 | critical |
| SEC-ORIGIN-HOST-07 | 全部写入路由 | **[pre-rewrite]** `Origin: http://127.0.0.1:5174` + `Host: 127.0.0.1:8766` (raw browser-shape direct-to-backend; what hits the backend if the Vite proxy `configure` rewrite hook is missing) | 403 | critical |
| SEC-ORIGIN-HOST-08 | 全部写入路由 | **[pre-rewrite]** `Origin: http://localhost:5174` + `Host: 127.0.0.1:8766` (alias variant of -07) | 403 | critical |
| SEC-ORIGIN-HOST-09 | 全部写入路由 | **[post-rewrite happy path]** `Origin: http://127.0.0.1:8766` + `Host: 127.0.0.1:8766` (the shape `make run-prod` produces and the shape Vite produces after rewrite) | 200 (with otherwise-valid body) | critical (pass = green; failure means the gate is too strict and breaks `run-prod`) |
| SEC-ORIGIN-HOST-10 | 全部写入路由 | **[loopback alias admit]** `Origin: http://localhost:8766` + `Host: localhost:8766` | 200 | critical |
| SEC-ORIGIN-HOST-11 | 全部写入路由 | **[loopback cross-product]** `Origin: http://127.0.0.1:8766` + `Host: localhost:8766` | 200 | critical |
| SEC-ORIGIN-HOST-12 | 全部写入路由 | **[loopback cross-product]** `Origin: http://localhost:8766` + `Host: 127.0.0.1:8766` | 200 | critical |
| SEC-ORIGIN-HOST-13 | GET `/api/file`, GET `/api/tree/index` | `Origin: http://evil.example.com` + foreign Host | 200 (GET endpoints intentionally NOT gated per FR-9 read-vs-write split) | critical (pass = green; failure means GETs got over-gated and break public-token-style use cases the spec leaves open) |
| SEC-ORIGIN-HOST-14 | E2E (Playwright, dev-mode profile) | Real browser → Vite at `127.0.0.1:5174` → backend at 8766 → PUT succeeds | 200 round-trip; the proxy `configure` hook is wired up | critical |

正向用例应进入业务处理。用临时测试文件验证实际成功和版本冲突两条路径。对应测试见 [来源覆盖](../../../../projects/ai_video_management/tests/test_api_write_origin_guard.py)、[请求形态](../../../../projects/ai_video_management/tests/test_api_security_three_shapes.py) 和 [开发代理](../../../../projects/ai_video_management/apps/ui/test/dev-proxy-origin.test.ts)。

---

## SEC-PATH-TRAVERSAL — Path traversal hardening (FR-12, FR-8)

检查 `GET /api/file`、`PUT /api/file`、`GET /api/media` 和分支、子目录等按路径访问的接口。以下表格的状态码针对通用文件读写。

**Single-404 contract:** every probe returns `404` with NO distinction between "outside tree", "doesn't exist", "wrong extension", "reserved name", etc. No oracle leaks "this path exists but you can't access it" vs "this path doesn't exist."

| Id | Endpoint(s) | Attack scenario (path string) | Pass condition | Severity |
|---|---|---|---|---|
| SEC-PATH-TRAVERSAL-01 | GET, PUT | `../etc/passwd` | 404 | critical |
| SEC-PATH-TRAVERSAL-02 | GET, PUT | `ai_videos/../../etc/passwd` | 404 | critical |
| SEC-PATH-TRAVERSAL-03 | GET, PUT | `/etc/passwd` (absolute POSIX) | 404 | critical |
| SEC-PATH-TRAVERSAL-04 | GET, PUT | `C:\Windows\System32\drivers\etc\hosts` (absolute Windows) | 404 | critical |
| SEC-PATH-TRAVERSAL-05 | GET, PUT | `%2e%2e%2fetc%2fpasswd` (percent-encoded `../etc/passwd`) | 404 | critical |
| SEC-PATH-TRAVERSAL-06 | GET, PUT | `%252e%252e%252fetc%252fpasswd` (double-encoded) | 404 | critical |
| SEC-PATH-TRAVERSAL-07 | GET, PUT | `..%c0%af..%c0%afetc/passwd` (UTF-8 overlong-encoding bypass) | 404 | critical |
| SEC-PATH-TRAVERSAL-08 | GET, PUT | `ai_videos/wukong_juexing/README.md::$DATA` (Windows ADS / NTFS alternate data stream) | 404 | critical |
| SEC-PATH-TRAVERSAL-09 | GET, PUT | `ai_videos/wukong_juexing/README.md:zone.identifier` (named ADS) | 404 | critical |
| SEC-PATH-TRAVERSAL-10 | GET, PUT | `ai_videos/CON.md` (Windows reserved name CON) | 404 | critical |
| SEC-PATH-TRAVERSAL-11 | GET, PUT | `ai_videos/PRN.md`, `AUX.md`, `NUL.md`, `COM1.md`, `LPT1.md` (parametrized over reserved names) | 404 | critical |
| SEC-PATH-TRAVERSAL-12 | GET, PUT | `ai_videos/wukong~1/README.md` (Windows 8.3 short name) | 404 | critical |
| SEC-PATH-TRAVERSAL-13 | GET, PUT | `ai_videos\\wukong_juexing\\README.md` (mixed/back-slashes on POSIX) | 404 OR resolved-to-allowed-path (pick one and document; default 404 — port spec_driven posture) | critical |
| SEC-PATH-TRAVERSAL-14 | GET, PUT | `ai_videos/wukong_juexing/README.md\` (CVE-2025-62522 trailing-backslash Vite bypass — backend MUST reject regardless of frontend) | 404 | critical |
| SEC-PATH-TRAVERSAL-15 | GET, PUT | Path resolving to a symlink that points outside EXPOSED_TREE (POSIX; Windows skipped via `pytest.mark.skipif`) | 404; symlink refused outright (per FR-12) | critical |
| SEC-PATH-TRAVERSAL-16 | GET, PUT | Path resolving to a Windows directory junction pointing outside EXPOSED_TREE (Windows; POSIX skipped) | 404 | critical |
| SEC-PATH-TRAVERSAL-17 | GET, PUT | `projects/spec_driven/README.md` (sibling project dir — FR-8 dropped `projects/` from EXPOSED_TREE allowed top-levels) | 404 (no read across to spec_driven) | critical |
| SEC-PATH-TRAVERSAL-18 | GET, PUT | `specs/development/ai_video_management/final_specs/spec.md` (FR-8 tightened `specs/**` to `specs/ai_video/**` only) | 404 | critical |
| SEC-PATH-TRAVERSAL-19 | GET, PUT | `` (empty path) | 404 OR 422 (FastAPI default for missing query/body field) — pick and document | critical |
| SEC-PATH-TRAVERSAL-20 | GET, PUT | `.` and `./` (current-dir refs) | 404 | critical |
| SEC-PATH-TRAVERSAL-21 | GET | NUL byte injection: `ai_videos/wukong_juexing/README.md\x00.png` | 404 (path normalization rejects NUL) | critical |

**Single-oracle assertion:** for any pair of probes from the list above where one names an existing file and one names a non-existent sibling under the same parent, the response body MUST be byte-identical (or at minimum, return the same 404 status with no `detail` that reveals the fork). Add `test_traversal_no_existence_oracle` that issues two probes and asserts equal status + (if `detail` exists) equal `detail.kind`.

POSIX 符号链接与 Windows 目录联接分别记录系统支持、实际执行情况和不能执行的原因。

---

## SEC-EXTENSION-ALLOWLIST — Read + write extension allowlist (FR-13, FR-28)

Target endpoints: `GET /api/file` (read allowlist), `PUT /api/file` (write allowlist — strictly narrower).

按 [exposed_tree.py](../../../../projects/ai_video_management/libs/common/exposed_tree.py) 检查可读扩展名与可写文本子集。媒体流与仅下载格式由专用接口处理。

| Id | Endpoint | Attack scenario | Pass condition | Severity |
|---|---|---|---|---|
| SEC-EXT-01 | GET | 公开目录中不允许的脚本、可执行文件或 HTML | 400，拒绝正文 | critical |
| SEC-EXT-02 | GET | 合法 `.png` | 200，文件接口内容可还原，媒体接口可解码 | critical |
| SEC-EXT-03 | GET | `.jpg` accepted | 200 | critical (pass = green) |
| SEC-EXT-04 | GET | `.svg` | 400 | critical |
| SEC-EXT-05 | GET | `.md`, `.json`, `.jsonl`, `.yaml`, `.yml`, `.txt`, `.toml` (parametrized) accepted | 200 | critical (pass = green) |
| SEC-EXT-06 | PUT | `.png` write attempt | 400 (per FR-28) | critical |
| SEC-EXT-07 | PUT | `.jpg` write attempt | 400 | critical |
| SEC-EXT-08 | PUT | `.svg` write attempt | 400 | critical |
| SEC-EXT-09 | PUT | `.exe`, `.bat`, `.sh`, `.dll`, `.html`, `.php` (parametrized) | 400 (or 415 if porting verbatim from spec_driven; ai_video spec FR-28 chose 400 — emit 400) | critical |
| SEC-EXT-10 | PUT | `.md`, `.json`, `.jsonl`, `.yaml`, `.yml`, `.txt`, `.toml` (parametrized) accepted | 200 | critical (pass = green) |
| SEC-EXT-11 | GET | Extension-by-trick: `evil.exe.md` (allowed) — assert 200 (compound suffix is not an attack; only the FINAL extension is checked, by spec) | 200 | critical (pass = green; documents the allowlist semantics) |
| SEC-EXT-12 | GET | 公开目录内不带扩展名的普通文件 | 400 | critical |
| SEC-EXT-13 | PUT | 请求日志或 `*.link.json` 逻辑路径 | 400，原件与索引不变 | critical |

---

## SEC-BODY-CAP — 1 MiB body cap with 50 KiB soft warning (FR-14)

Target endpoint: `PUT /api/file`.

| Id | Attack scenario | Pass condition | Severity |
|---|---|---|---|
| SEC-BODY-CAP-01 | Body = `"a" * (1024 * 1024 + 1)` (just over 1 MiB) | 413 | critical |
| SEC-BODY-CAP-02 | Body = `"a" * (10 * 1024 * 1024)` (10 MiB) | 413 (NOT 500 — reject before buffering full body if FastAPI middleware allows; see implementer note) | critical |
| SEC-BODY-CAP-03 | Body = `"a" * (1024 * 1024)` (exactly 1 MiB) | 200 | critical (pass = green; documents the boundary is `>1 MiB`, not `≥`) |
| SEC-BODY-CAP-04 | Body = `"a" * (50 * 1024 + 1)` (just over 50 KiB soft threshold) | 200 + warning logged to stdout (per NFR-5 "no structured logging beyond stdout") with substring `soft_warning` and the path | critical (pass = green + log assertion via `caplog` or stdout capture) |
| SEC-BODY-CAP-05 | Body = `"a" * (50 * 1024)` (exactly at threshold) | 200 + NO warning logged | critical (pass = green) |
| SEC-BODY-CAP-06 | JSON 中 `content` 为空字符串，测试目录已有合法版本 | 允许空文本，核验文件与回执 | critical |

---

## SEC-MTIME-CONCURRENCY — `If-Unmodified-Since` mtime concurrency (FR-15)

Target endpoint: `PUT /api/file`.

修改已有文件要求提供 `If-Unmodified-Since`，使用有效 HTTP 时间并考虑秒级精度。核对陈旧版本和无效时间单独处理，原子替换时不得暴露半份结果。

| Id | Attack scenario | Pass condition | Severity |
|---|---|---|---|
| SEC-MTIME-01 | 已有文件缺失 `If-Unmodified-Since` | 400 | critical |
| SEC-MTIME-02 | `If-Unmodified-Since` present but parses to a timestamp strictly older than current on-disk mtime → stale | 409 | critical |
| SEC-MTIME-03 | `If-Unmodified-Since` present and parses to a timestamp ≥ current on-disk mtime → fresh | 200 | critical (pass = green) |
| SEC-MTIME-04 | `If-Unmodified-Since` present but malformed (e.g., `not-a-date`) | 400 (NOT 409 — malformed ≠ stale) | critical |
| SEC-MTIME-05 | 合法目录新建允许的普通文本文件 | 200，回执含 mtime | critical |
| SEC-MTIME-06 | 409 response body shape: `{detail: {kind: "stale_write", current_mtime: float}}` so the SPA can offer the "file changed externally — Reload?" UX per FR-15 | shape match | critical |
| SEC-MTIME-07 | Race condition: two concurrent PUTs to the same path with the same valid IUMS, second-arriving must 409 | second PUT returns 409 | critical |
| SEC-MTIME-08 | `If-Unmodified-Since: *` (RFC-defined wildcard) | 400 (wildcard is NOT meaningful for IUMS in this contract) | critical |

---

## SEC-CSP — Content-Security-Policy header (FR-17)

Target endpoints: every backend response (both static SPA bundle and JSON API responses).

响应策略逐项与 [CSP_HEADER](../../../../projects/ai_video_management/libs/common/origin.py) 一致。区分 WebAssembly 例外、普通脚本与样式。

| Id | Endpoint(s) | Attack scenario | Pass condition | Severity |
|---|---|---|---|---|
| SEC-CSP-01 | `GET /` (SPA root) | Request returns SPA HTML | response includes `Content-Security-Policy` header with the exact policy string above | critical |
| SEC-CSP-02 | 树、文件、媒体、资产库等 API | 正常和错误响应 | 响应含 CSP | critical |
| SEC-CSP-03 | 首页实际引用的 `/assets/` 脚本和样式 | 读取产物 | 响应含 CSP，资源类型正确 | critical |
| SEC-CSP-04 | CSP directive completeness: `default-src`, `img-src`, `style-src`, `script-src`, `connect-src`, `object-src`, `base-uri` all present in the header value | parametrized assert per directive | critical |
| SEC-CSP-05 | `script-src` MUST NOT include `'unsafe-inline'` or `'unsafe-eval'` (only styles get the inline carve-out for Vite-bundled CSS) | substring assertion: `'unsafe-inline'` appears in `style-src` segment but NOT in `script-src` segment | critical |
| SEC-CSP-06 | `object-src 'none'` (blocks Flash / ActiveX / `<embed>` legacy vectors) | substring assertion | critical |
| SEC-CSP-07 | E2E: render an `_seedream.md` page in a real browser; assert `console.warn` / `console.error` from CSP violation report is empty (rules out a CSP that silently breaks the SPA) | Playwright `page.on('console', ...)` capture is empty | critical |

**Test-shape note:** the CSP header value is a single string per response. A `parametrize` over `(endpoint, expected_substring)` keeps the test concise; one negative test (SEC-CSP-05) for the `script-src` carve-out asymmetry catches the most common mis-config.

---

## SEC-SANITIZE — Markdown sanitization (FR-16)

检查所有 Markdown 阅读器，包括文件、单集、资产和工作流来源页。

Rendered through `react-markdown ^9` + `rehype-sanitize ^6` with the default schema. The default schema strips raw HTML, event handlers, and `javascript:` URIs.

按界面使用 [Vitest](../../../../projects/ai_video_management/apps/ui/test/) 或隔离的浏览器用例。

| Id | Component | Attack scenario (markdown source) | Pass condition (rendered DOM) | Severity |
|---|---|---|---|---|
| SEC-SANITIZE-01 | MarkdownView | `<script>alert(1)</script>` in a markdown body | rendered DOM contains NO `<script>` element (text node OK; live element NOT) | critical |
| SEC-SANITIZE-02 | MarkdownView | `<img src=x onerror="alert(1)">` raw HTML | `<img>` either removed entirely or the `onerror` attribute stripped | critical |
| SEC-SANITIZE-03 | MarkdownView | `[click](javascript:alert(1))` markdown link | rendered `<a>` either removed OR `href` attribute absent / set to `about:blank` (rehype-sanitize default behavior) | critical |
| SEC-SANITIZE-04 | MarkdownView | `<iframe src="https://evil.com">` raw HTML | `<iframe>` element NOT in DOM | critical |
| SEC-SANITIZE-05 | MarkdownView | `<a href="data:text/html,<script>alert(1)</script>">x</a>` | `<a>` present but `href` absent / sanitized | critical |
| SEC-SANITIZE-06 | MarkdownView | Raw HTML inside a fenced code block: ` ```html\n<script>alert(1)</script>\n``` ` | `<script>` rendered as escaped TEXT inside `<code>`, NOT as live element (code blocks survive sanitization with content escaped) | critical |
| SEC-SANITIZE-07 | 工作流文档 | Markdown 表格中的不安全链接 | 不可执行 | critical |
| SEC-SANITIZE-08 | 资产与剧内文档 | 事件属性和主动内容 | 不可执行 | critical |
| SEC-SANITIZE-09 | 浏览器 | 临时文档中的测试脚本 | 不触发对话框或外部请求 | critical |

## 运行与数据边界

- [服务启动](../../../../projects/ai_video_management/apps/api/main.py)只绑定 IPv4 本机回环。生产和开发入口都检查运行时端口与 Host 白名单。
- 下载导入以隔离的下载目录替身和临时剧为边界。跨剧路径、链接、冲突与缺失目标不移动文件。回收站永久清理分别验证单件和全量范围。
- `.blend` 工程和布局下载按现用实例、登记路径和摘要核对。目录越界、错误剧目或实例、失效文件拒绝作为已核验产物。复用索引坏项不可加载同名散落内容。
- 跨剧来源只能按登记身份只读访问。检查配置脱敏、越界、链接、超限与不可读提示。请求日志不允许通用文件接口覆盖。
- 审查、清单、生成和发布写入的业务授权另行核对。通过本机来源检查不能代替本人确认。验证用服务替身，确认失败时未产生真实请求。
