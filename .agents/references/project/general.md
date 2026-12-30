# Project refs — task-type-agnostic

Cross-cutting rules about the *outputs* of every spec-driven project (everything under `projects/{name}/`), independent of stage.

按 `CONVENTIONS.md` 的「Goal-driven execution」和「Stage playbooks and reference docs」按需读取。开发项目同时按 `development.md` 执行。项目特有要求和例外写入 `specs/{type}/{name}/` 并说明范围。

## Common principles

*(intentionally empty in v1 — AI dramas use dedicated production tools; their rules live in `.agents/skills/ai-videos-pipeline/`. Add here only when a rule genuinely spans task types; most rules start in a `<task_type>.md` and only graduate here once a sibling task type adopts the same constraint.)*

## What does NOT belong here

- Project-specific facts → `specs/{type}/{name}/`.
- Harness workflow contracts → `CONVENTIONS.md`.
- Stage-time-of-use lessons (interview probe shape, validation severity, etc.) → `.agents/references/{stage}/`.
