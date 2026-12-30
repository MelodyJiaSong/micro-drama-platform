# Validation refs — task-type-agnostic

以用户的验收目标、当前约定与实际受影响的功能选择验证方法。使用项目要求的专门验收、审计与独立审查。

## Principles

### 1. Validate the contract, not the implementation

Tests that mirror the implementation pass when the implementation is wrong in a way the test was also wrong. Tests that mirror the **consumer's contract** catch contract drift. Ask: "what does the next stage / the next layer / the user actually consume from this artifact?" — and walk the test that way.

### 2. Severity flows from blast radius, not recency

A subtle XSS in a markdown renderer is `critical` even if never exploited; a flaky test that breaks the cache cadence is `warning` even if it broke five builds this week. Map issue → blast radius, not by recency.

### 3. Skipping is a feature, not a failure

A test that skips with a clear reason on platforms it can't run is healthy. A test that silently passes because its assertions don't fire is a hidden bug. Prefer `pytest.mark.skipif(reason=...)` and the e2e equivalent; never disable a test by deleting assertions.

### 4. Manual walkthrough is a level too

按任务检查对比度、键盘焦点、动效、交互反馈和延迟。需要人工判断的内容明确标为未审。用户明确保留给本人的批准不可代替。

### 5. 记录验证证据

记录覆盖范围、实际执行结果、未跑原因和阻断项。保留项目明确要求的审计和证据。通用开发不用为每级测试补造固定事件。

### 6. 确认验收范围

对照产品实际入口和用户目标，检查规格中的排除项是否与其他承诺冲突。能从现行规范和实现确认的直接修正。无法验证的内容如实列出。

*(Originated from run `spec_driven-006` — FR-9 carved out the dev-server flow that FR-39 advertised, and the bug shipped past validation.)*

### 7. Validate the post-mutation shape when a request crosses a header-mutating layer

When a request crosses a reverse proxy, a same-process router, a CDN, or any layer that mutates `Origin` / `Host` / auth headers, the unit-test set MUST cover BOTH the **pre-mutation** shape (what the browser sends) AND the **post-mutation** shape (what the gate sees). Mocking the proxy is fine; mocking it away is not. Severity: missing either case → `blocker` when a header-mutating proxy exists in the dev workflow.

*(Originated from run `spec_driven-006` — the Origin/Host middleware unit tests covered only the post-rewrite shape; the missing Vite proxy `configure` hook went undetected.)*

### 8. Pinned items survive regeneration

按 `CONVENTIONS.md` 的「更新与数据保护」执行。涉及 `promoted.md` 时，对照固定内容核对更新结果。遗漏固定内容为 `critical`，错放且未说明归属为 `blocker`。没有固定内容的任务不创建该文件。

## Standard severity policy

| Class | Severity | Halt? |
|---|---|---|
| Security failure (any SEC-* check) | `critical` | Yes, immediately; no revision rounds without explicit user approval. |
| Path traversal / sandbox escape | `critical` | Yes. |
| Acceptance criterion failure | `blocker` | 验收前修复并复验，仍未满足时报告受阻范围。 |
| BDD scenario failure on golden path | `blocker` | 验收前修复并复验，仍未满足时报告受阻范围。 |
| Hard performance budget missed | `blocker` | 验收前修复并复验，仍未满足时报告受阻范围。 |
| ARIA / a11y mandatory check fail | `blocker` | 验收前修复并复验，仍未满足时报告受阻范围。 |
| A11y "Recommended" gap | `warning` | Logged; never halts. |
| Observe-only metric outside expected range | `warning` | Logged; never halts. |

## Update protocol

记录经验来源与适用范围。升级共用规范按 `CONVENTIONS.md` 的「用户报问题」处理。
