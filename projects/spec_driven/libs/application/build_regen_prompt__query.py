from __future__ import annotations

from pathlib import Path

from libs.application.regen_prompt__qdto import RegenPromptQdto
from libs.common.exposed_tree import ExposedTree
from libs.common.safe_resolve import SafeResolver
from libs.common.stages import Stages
from libs.domain.regen_prompt__error import InvalidSelection, PromptTooLarge

SOFT_LIMIT_BYTES: int = 50 * 1024
HARD_LIMIT_BYTES: int = 1_048_576

_AUTONOMOUS_IMPERATIVE = """\
Do NOT ask the user or call any user-input tool for intermediate choices.
Record material assumptions, verify the result and report unresolved issues.
Required human approvals, scope limits and audit obligations still apply.
"""

_UPDATE_SCOPE = """\
Read `AGENTS.md` and `CONVENTIONS.md`, including 更新与数据保护. Update only the selected development outputs.
Choose the method and checks based on the current goal and evidence. No prescribed team or stage sequence is required.
Project history is context. Superseded instructions in prior requests, examples and logs do not define the current workflow.
Inspect the working tree first. Preserve user edits, other sessions' work, source material, fixed items in `promoted.md`, logs and audit evidence.
A selection does not authorize deleting a directory or rebuilding unrelated outputs. Record the actual changes and verification.
"""


class BuildRegenPromptQuery:
    def __init__(self, exposed: ExposedTree, resolver: SafeResolver) -> None:
        self._exposed = exposed
        self._resolver = resolver
        self._root = exposed.root

    def execute(
        self,
        project_type: str,
        project_name: str,
        stages: list[str],
        modules: dict[str, list[str]] | None,
        autonomous: bool,
    ) -> RegenPromptQdto:
        if project_type != "development" or not project_name or project_name in {".", ".."} or any(
            char in project_name for char in "/\\:"
        ):
            raise InvalidSelection("development_project_required")
        modules = modules or {}
        if not stages or len(set(stages)) != len(stages) or set(modules).difference(stages):
            raise InvalidSelection("invalid_stage_selection")
        for stage_id in stages:
            stage = Stages.by_id(stage_id)
            if stage is None:
                raise InvalidSelection("unknown_stage")
            requested = modules.get(stage_id)
            if requested is not None and (
                not requested or set(requested).difference(m.id for m in stage.modules)
            ):
                raise InvalidSelection("invalid_module_selection")
        parts: list[str] = []
        header = "# EXECUTION MODE: AUTONOMOUS" if autonomous else "# EXECUTION MODE: INTERACTIVE"
        parts.append(header)
        parts.append("")
        if autonomous:
            parts.append(_AUTONOMOUS_IMPERATIVE)

        parts.append("## Project")
        parts.append("")
        parts.append(f"- type: `{project_type}`")
        parts.append(f"- name: `{project_name}`")
        parts.append("")

        parts.append("Historical project input follows. Apply current repository rules and later corrections.\n")
        revised_block, raw_only = self._inline_user_intent(project_type, project_name)
        parts.append(revised_block)

        follow_ups_block, follow_ups_count = self._inline_follow_ups(
            project_type, project_name, "" if raw_only else revised_block
        )
        parts.append(follow_ups_block)

        for stage_id in stages:
            parts.append(
                self._render_stage_section(
                    project_type, project_name, stage_id, modules.get(stage_id)
                )
            )

        parts.append(self._constraints_section(stages))

        prompt = "\n".join(parts).rstrip() + "\n"
        size = len(prompt.encode("utf-8"))
        if size >= HARD_LIMIT_BYTES:
            raise PromptTooLarge(size)

        warning: dict[str, object] | None = None
        if size > SOFT_LIMIT_BYTES:
            warning = {"kind": "approaching_ceiling", "bytes": size, "soft_limit": SOFT_LIMIT_BYTES}

        return RegenPromptQdto(
            prompt=prompt,
            warning=warning,
            selected_stages_count=len(stages),
            follow_ups_count=follow_ups_count,
            autonomous=autonomous,
            bytes_len=size,
        )

    def _inline_user_intent(self, project_type: str, project_name: str) -> tuple[str, bool]:
        revised_rel = f"specs/{project_type}/{project_name}/user_input/revised_prompt.md"
        raw_rel = f"specs/{project_type}/{project_name}/user_input/raw_prompt.md"
        revised_path = self._safe_path(revised_rel)
        raw_path = self._safe_path(raw_rel)
        if revised_path is not None and revised_path.is_file():
            body = revised_path.read_text(encoding="utf-8").rstrip()
            return (
                f"## Revised prompt\n\n_From `{revised_rel}` (raw + every follow-up in numeric order)._\n\n{body}\n",
                False,
            )
        if raw_path is not None and raw_path.is_file():
            body = raw_path.read_text(encoding="utf-8").rstrip()
            return (
                f"## Raw prompt (no revised yet)\n\n_From `{raw_rel}`._\n\n{body}\n",
                True,
            )
        return ("## Revised prompt\n\n_(no user_input files found)_\n", False)

    def _inline_follow_ups(
        self, project_type: str, project_name: str, revised_block: str
    ) -> tuple[str, int]:
        rel_dir = f"specs/{project_type}/{project_name}/user_input/follow_ups"
        dir_path = self._safe_path(rel_dir)
        if dir_path is None or not dir_path.is_dir():
            return ("## Follow-ups\n\n_(no follow-ups present)_\n", 0)
        # tools/followup.py owns the monthly files and already merges them into revised_prompt.md.
        files = sorted(p for p in dir_path.glob("*.md") if p.is_file() and not p.is_symlink())
        if not files:
            return ("## Follow-ups\n\n_(no follow-ups present)_\n", 0)
        chunks = ["## Follow-ups", ""]
        for f in files:
            body = f.read_text(encoding="utf-8").strip()
            chunks.append(f"### Follow-up: `{f.name}`")
            chunks.append("")
            # Only an exact, complete entry already included in the revised input can be elided.
            if body and f"\n{body}\n" in revised_block:
                chunks.append("Included in the revised project input above.")
            else:
                chunks.append(body)
            chunks.append("")
        return ("\n".join(chunks), len(files))

    def _render_stage_section(
        self,
        project_type: str,
        project_name: str,
        stage_id: str,
        selected_modules: list[str] | None,
    ) -> str:
        stage = Stages.by_id(stage_id)
        if stage is None:
            raise InvalidSelection("unknown_stage")
        modules = list(stage.modules)
        if selected_modules is not None:
            sel = set(selected_modules)
            modules = [m for m in modules if m.id in sel]
        chunks: list[str] = [f"## Stage {stage.label}", ""]
        target = f"projects/{project_name}/" if stage.id == "execution" else f"specs/{project_type}/{project_name}/{stage.folder}/"
        chunks.append(f"_Folder:_ `{target}`")
        chunks.append("")
        chunks.append(f"_Invocation:_ {stage.invocation}")
        chunks.append("")
        chunks.append("_Modules selected:_")
        chunks.append("")
        if modules:
            for m in modules:
                path = target if stage.id == "execution" else m.relative_path
                chunks.append(f"- `{path}` — {m.label}: {m.description}")
        else:
            chunks.append("- (no modules selected)")
        chunks.append("")

        promoted_rel = f"specs/{project_type}/{project_name}/{stage.folder}/promoted.md"
        promoted_path = self._safe_path(promoted_rel)
        if promoted_path is not None and promoted_path.is_file():
            body = promoted_path.read_text(encoding="utf-8").strip()
            if body:
                chunks.append("### Pinned items (MUST survive regeneration)")
                chunks.append("")
                chunks.append(
                    f"_From `{promoted_rel}` — INPUT, not output. Insert verbatim at natural points; orphans go to a trailing `## Pinned items (orphaned)` section in the originally-pinned source file._"
                )
                chunks.append("")
                chunks.append(body)
                chunks.append("")
        return "\n".join(chunks)

    def _constraints_section(self, selected_stages: list[str]) -> str:
        chunks: list[str] = ["### Constraints", ""]
        chunks.append(_UPDATE_SCOPE)
        chunks.append("")
        if selected_stages:
            chunks.append(f"_Selected stages this run:_ {', '.join(selected_stages)}.")
            chunks.append("")
        return "\n".join(chunks)

    def _safe_path(self, rel: str) -> Path | None:
        return self._resolver.resolve(rel)
