from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]


def run_tool(root: Path, name: str, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(root / "tools" / name), *args],
        cwd=root, capture_output=True, text=True, encoding="utf-8", check=False,
    )


@pytest.fixture
def skill_repo(tmp_path: Path) -> Path:
    (tmp_path / "tools").mkdir()
    shutil.copyfile(REPO / "tools" / "check_agent_skills.py", tmp_path / "tools" / "check_agent_skills.py")
    source = tmp_path / ".agents" / "skills" / "ai-videos-test"
    source.mkdir(parents=True)
    (source / "SKILL.md").write_text(
        "---\nname: ai-videos-test\ndescription: 中文工作流\n---\n\n正文直接由 Kimi 发现。\n",
        encoding="utf-8",
    )
    return tmp_path


def test_skill_check_accepts_shared_source_without_writing(skill_repo: Path) -> None:
    source = skill_repo / ".agents" / "skills" / "ai-videos-test" / "SKILL.md"
    before = source.stat().st_mtime_ns
    result = run_tool(skill_repo, "check_agent_skills.py")
    assert result.returncode == 0 and "1 shared Kimi / Codex skills checked" in result.stdout
    assert source.stat().st_mtime_ns == before
    assert not (skill_repo / ".claude").exists()
    assert not (skill_repo / ".agents" / "skill-aliases.json").exists()


@pytest.mark.parametrize("frontmatter,error", [
    ("name: wrong\ndescription: 中文工作流", "skill name"),
    ("name: ai-videos-test\ndescription: ''", "description"),
    ("name: ai-videos-test\ndescription: 中文工作流\nmetadata:\n  claude:\n    argument-hint: x", "legacy Claude metadata"),
    ("name: ai-videos-test\ndescription: 中文工作流\ntype: unknown", "unsupported Kimi skill type"),
])
def test_skill_check_rejects_invalid_frontmatter(skill_repo: Path, frontmatter: str, error: str) -> None:
    source = skill_repo / ".agents" / "skills" / "ai-videos-test" / "SKILL.md"
    source.write_text(f"---\n{frontmatter}\n---\n\n正文。\n", encoding="utf-8")
    result = run_tool(skill_repo, "check_agent_skills.py")
    assert result.returncode == 1 and error in result.stdout


def test_skill_check_requires_frontmatter(skill_repo: Path) -> None:
    source = skill_repo / ".agents" / "skills" / "ai-videos-test" / "SKILL.md"
    source.write_text("没有 frontmatter\n", encoding="utf-8")
    result = run_tool(skill_repo, "check_agent_skills.py")
    assert result.returncode == 1 and "missing frontmatter" in result.stdout


def test_kimi_project_config_only_declares_mcp() -> None:
    mcp = json.loads((REPO / ".kimi-code" / "mcp.json").read_text(encoding="utf-8"))
    assert {"codegraph", "media-generation"} <= set(mcp["mcpServers"])
    assert set(mcp) == {"mcpServers"}
    assert not (REPO / ".kimi-code" / "plugin").exists()
    assert not (REPO / ".kimi-code" / "hooks").exists()
    assert not list((REPO / ".kimi-code").rglob("hooks.json"))
    assert not list((REPO / ".kimi-code").rglob("kimi.plugin.json"))
    assert not list((REPO / ".kimi-code").rglob("repo_hook.py"))


def test_shared_mcp_matches_both_runtime_configs() -> None:
    shared = json.loads((REPO / ".agents/mcp.json").read_text(encoding="utf-8"))["mcpServers"]
    kimi = json.loads((REPO / ".kimi-code/mcp.json").read_text(encoding="utf-8"))["mcpServers"]
    codex = tomllib.loads((REPO / ".codex/config.toml").read_text(encoding="utf-8"))["mcp_servers"]
    assert shared == kimi == codex
    assert not (REPO / "CLAUDE.md").exists()
    assert not (REPO / ".claude/settings.json").exists()


def test_config_sync_detects_drift_and_rejects_unknown_fields(tmp_path: Path) -> None:
    from tools.sync_agent_config import render

    (tmp_path / ".agents").mkdir()
    source = tmp_path / ".agents/mcp.json"
    source.write_text(json.dumps({"mcpServers": {"demo": {"command": "python", "args": ["中文", r"C:\a\b"], "env": {"MODE": "local"}}}}), encoding="utf-8")
    result = render(tmp_path)
    assert tomllib.loads(result[".codex/config.toml"])["mcp_servers"] == json.loads(result[".kimi-code/mcp.json"])["mcpServers"]
    (tmp_path / "tools").mkdir()
    shutil.copyfile(REPO / "tools/sync_agent_config.py", tmp_path / "tools/sync_agent_config.py")
    assert run_tool(tmp_path, "sync_agent_config.py", "--check").returncode == 1
    assert run_tool(tmp_path, "sync_agent_config.py", "--fix").returncode == 0
    assert run_tool(tmp_path, "sync_agent_config.py", "--check").returncode == 0
    (tmp_path / ".codex/config.toml").write_text('model="drift"', encoding="utf-8")
    assert run_tool(tmp_path, "sync_agent_config.py", "--check").returncode == 1
    source.write_text('{"mcpServers":{"demo":{"command":"python","unknown":true}}}', encoding="utf-8")
    with pytest.raises(ValueError, match="未知字段"):
        render(tmp_path)


def test_shared_sources_do_not_instruct_retired_workflows() -> None:
    """Scan active global sources only. Exclude individual works, audit trails and history."""
    docs = [REPO / name for name in (
        "AGENTS.md", "README.md", "CONVENTIONS.md", "projects/ai_video_management/README.md",
        "ai_videos/edu_videos/README.md",
        "specs/development/ai_video_management/final_specs/spec.md",
        "projects/spec_driven/README.md", "specs/development/spec_driven/final_specs/spec.md",
        "projects/spec_driven/libs/application/build_regen_prompt__query.py",
        "projects/spec_driven/libs/common/stages.py",
        "projects/spec_driven/apps/ui/src/components/RegeneratePanel.tsx",
        "projects/rsi_content_agent/README.md", "specs/development/rsi_content_agent/research.md",
        "projects/rsi_content_agent/libs/common/config.py",
        "projects/rsi_content_agent/libs/infrastructure/readers/source__reader.py",
        "projects/rsi_content_agent/libs/infrastructure/writers/source__writer.py",
        "projects/rsi_content_agent/libs/application/commands/workspace__command.py",
        "projects/rsi_content_agent/apps/ui/src/main.jsx",
        "seedance_prompts/README.md", "seedance_prompts/long_form/README.md",
        "seedance_prompts/long_form/multishot_sequences.md", "seedance_prompts/long_form/timeline_prompting.md",
    )]
    docs.extend(p for p in (REPO / ".agents").rglob("*") if p.suffix in {".md", ".json", ".toml"})
    for project in ("ai_video_management", "spec_driven"):
        validation = REPO / "specs/development" / project / "validation"
        docs.extend(path for path in validation.glob("*.md") if path.name != "promoted.md")
    retired = re.compile(
        r"\.kimi-code[/\\]plugin|kimi\.plugin\.json|repo_hook\.py|\bfollowup\.py\s+--hook"
        r"|/(?:assets|character-review)\?|\b(?:AssetOverviewPage|SharedAssetsPage|CharacterReviewPage)\b"
        r"|/api/(?:asset-overview|character-videos)\b|tools/character_review\.py"
        r"|\b(?:shot_take|skill_pack)\.py\s+submit\b|\bshot_pack\.py\s+(?:invalidate|upload)\b"
        r"|\bskill_run\.py\b[^\n`]*(?:--auto-approve|--until\s+submit)\b"
        r"|\breview_run\.py\s+(?:confirm|adjudicate|migrate|drop-slot)\b"
        r"|--attest-log\b|drama-assets/v1\b|(?:filming|prompts)\.json\b|/(?:group|scene)-preview\b"
        r"|faster[-_]whisper|scene_board\.py|--skip-gate\b|三模块系统契约"
        r"|三模块 POC|工作流下的三模块|AI Video 三模块编排入口|管理应用里实现三模块|每模块(?:一个|独立)JSON|其他剧兼容旧 scenes|独立审稿继续使用 Kimi 单审"
        r"|\.claude[/\\]|/api/concat-episode\b|/shared-assets\?"
        r"|\bDEFAULT_STAGES\b|read-zero|spawn (?:researcher|level-specialist) workers"
        r"|six-stage pipeline|max_iterations: 3|pipeline\.halted|playbooks/(?:interview|research|validation)\.md"
        r"|3[- ]revision[- ]round|level-specialist-\d+|^ +role: researcher|stage 6 runtime validation"
        r"|regen\.delete\.|regen-delete pass|deletion entry|followup\.py new[^\n`]*--stage\b"
        r"|CUTOFF.?(?:` ?)?的豁免|规则只管新产物|2026-10-12 起的条|旧剧沿用旧导航"
        r"|regeneration deletes prior outputs|claude --print|\bStop hook\b|/plugins install"
        r"|一個提示內做多鏡頭|每條都是可直接複製的完整提示|完整實作流程（建議照這個跑）|specs/edu_video/ai_videos/",
        re.I,
    )
    # The spec_driven app still exposes these endpoints for development work.
    management_only = re.compile(
        r"/api/(?:regen-prompt|promote|actors/generate|voices/generate)\b|/workflow/filming/shot-sizes"
        r"|/api/tree(?![/\w-])|FilmingKnowledgePage"
        r"|\b(?:ShotPairView|ShotlistTableView|RegeneratePanel)\b|三大模块仍可使用", re.I,
    )
    found = []
    for path in docs:
        for line, content in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            match = retired.search(content)
            if not match and "ai_video_management" in path.relative_to(REPO).parts:
                match = management_only.search(content)
            if match:
                found.append(f"{path.relative_to(REPO)}:{line} {match.group()}")
    assert not found, "\n".join(found)


def test_retired_asset_endpoints_have_no_second_entry() -> None:
    app = REPO / "projects/ai_video_management"
    for name in (
        "apps/ui/src/components/AssetOverviewPage.tsx", "apps/ui/src/components/SharedAssetsPage.tsx",
        "apps/ui/src/components/GroupPreviewPage.tsx", "apps/ui/src/components/SceneBoardPage.tsx",
        "apps/ui/src/components/SceneBoardView.tsx", "apps/ui/src/lib/groupPreview.ts", "apps/ui/src/lib/sceneBoard.ts",
        "apps/ui/src/components/CharacterReviewPage.tsx", "apps/ui/src/lib/assetOverview.ts",
        "apps/ui/src/components/FilmingKnowledgePage.tsx",
        "apps/api/routes/asset_overview__route.py", "libs/infrastructure/readers/asset_overview__reader.py",
    ):
        assert not (app / name).exists()
    for filename in ("character_review.py", "scene_board.py", "dreamina_image.py"):
        assert not (REPO / "tools" / filename).exists()
    for root, suffixes in (("apps/ui/src", {".tsx", ".ts"}), ("apps/api/routes", {".py"})):
        for path in (app / root).rglob("*"):
            if path.suffix not in suffixes or ".test." in path.name:
                continue
            content = path.read_text(encoding="utf-8")
            for retired in ('"/api/tree"', "规则从今天起只管新出片", "/api/tree?lazy=", "FILMING_KNOWLEDGE_PATH", "/shot-sizes",
                            ":storySection", "canonical_read_path", "三大模块仍可使用", "item.legacyPath", "const oldPaths:", '"/assets"', '"/character-review"', "/assets?drama=", "/api/asset-overview", "/api/character-videos",
                            "/group-preview", "/scene-preview", "旧版资料库", "pa-archives", "GroupPreviewPage", "SceneBoardPage", "/filming.json", "/prompts.json"):
                assert retired not in content, f"{path.relative_to(REPO)} restores {retired}"


def test_global_tools_do_not_execute_retired_workflows() -> None:
    banned = re.compile(
        r"faster[-_]whisper|--skip-gate\b|--attest-log\b|(?<![\w-])(?:filming|prompts)\.json\b"
        r"|\b(?:group|scene)-preview\?|\.kimi-code[/\\]plugin|repo_hook\.py|\bRENDER_CUTOFF\b"
        r"|\\nstage: 6\\nrole: validator|(?:from .+import|import)\s+dreamina_image\b"
        r"|\b_dm_submit\b|\bdreamina_ok\b|--only-engine\b|--engine dreamina\b|object_inventory\.toml\b"
        r"|(?:即梦|Dreamina) ?只用于视频|Codex 内置出图 → ElevenLabs"
    )
    found = []
    for path in (REPO / "tools").glob("*.py"):
        for line, content in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if match := banned.search(content):
                found.append(f"{path.name}:{line} {match.group()}")
    assert not found, "\n".join(found)
