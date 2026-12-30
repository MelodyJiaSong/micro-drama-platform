import shutil
import subprocess
from pathlib import Path

import pytest

from tools.git_hygiene import GitHygiene, HOOK, LIMIT


@pytest.fixture
def repo(tmp_path: Path) -> GitHygiene:
    git = GitHygiene(tmp_path)
    git.git("init", "-q")
    git.git("config", "user.name", "Test")
    git.git("config", "user.email", "test@example.invalid")
    git.git("config", "commit.gpgsign", "false")
    git.git("config", "tag.gpgsign", "false")
    git.git("config", "core.autocrlf", "false")
    shutil.copyfile(Path(__file__).parents[2] / ".gitignore", tmp_path / ".gitignore")
    git.git("add", ".gitignore")
    git.git("commit", "-qm", "initial")
    return git


def test_ignores_generated_files_but_keeps_sources(repo: GitHygiene):
    hidden = {
        "playwright_chromiumdev_profile-xx/Default/Cookies", "a.mp4.part-Frag24", ".env.production",
        "demo/movie.mp4", "work/sample.wav", "data/model.safetensors", "test/runtime/pw/cache/Default/index",
        "ai_videos/show/source.tiff", "studio/mix.aiff", "app/runtime.db-wal", "data/weights.gguf",
        "projects/demo/apps/ui/src/lib/.env.local", "projects/demo/apps/ui/src/lib/node_modules/index.js",
        "Pal98/HomePage.PAL/PAL/help.html", "Pal98/_capture/decode.lib", "a.tmp", "b.ytdl",
        "ai_videos/show/previews/p01/_internal/plates/p12.sha", "ai_videos/show/0_原作资料/_refs/clip.mp4",
        "ai_videos/show/_internal/research/youtube_search_demo.jsonl", "ai_videos/show/_internal/bodies.bytes",
        "ai_videos/xianjian_retake/2_世界观人设/_internal/island_pal98/review/test/611652a2-88b3-4c50-b28b-d230580d4969",
        "ai_videos/xianjian_retake/2_世界观人设/_internal/island_pal98/test_objects.json",
        "ai_videos/xianjian_retake/2_世界观人设/_internal/bed689/m50/yuhang_after_surfaces.json",
        "ai_videos/xianjian_retake/2_世界观人设/characters/c1/_internal/performance/web/nav08role/实际展开路径.json",
        "ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_take1/M01/err.txt",
        "ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_take1/M01/receipt.txt",
        "ai_videos/show/_internal/request_log.md", "ai_videos/show/_internal/archive.local.jsonl",
    }
    visible = {
        "ai_videos/xianjian_retake/2_世界观人设/_internal/bed689/m50/acceptance.json",
        "ai_videos/xianjian_retake/2_世界观人设/characters/c1/_internal/performance/web/nav08role/左栏覆盖.json",
        "ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_take1/M01/receipt.json",
        "ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_take1/M01/dispatch_error.txt",
        "ai_videos/show/_internal/err.txt",
        "ai_videos/xianjian_retake/2_世界观人设/characters/c1/_internal/performance/reviews/a/receipt.txt",
        "projects/demo/apps/ui/src/lib/helper.ts", ".env.example", "uv.lock", "Pal98/_capture/film.py",
        "ai_videos/show/0_原作资料/_refs/hero.png", "ai_videos/show/0_research/parts/section.md",
        "ai_videos/edu_videos/_shared/voice/host_m.wav", "ai_videos/show/_internal/asset_registry.json",
        "ai_videos/show/_internal/reviews/r1/checklist.json", "ai_videos/show/_internal/reviews/r1/archive.jsonl",
        "ai_videos/show/workflow.json", "ai_videos/show/scenes/st1/asset.toml", "ai_videos/show/cover.svg",
    }
    paths = "\0".join(sorted(hidden | visible)) + "\0"
    result = repo.git("check-ignore", "-z", "--stdin", "--no-index", data=paths.encode())
    assert set(result.decode().split("\0")[:-1]) == hidden


def test_staged_uses_index_bytes_even_after_worktree_edits(repo: GitHygiene):
    large = repo.root / "大量 数据.txt"
    large.write_bytes(b"x" * (LIMIT + 1))
    repo.git("add", "--", large.name)
    large.write_text("small now", encoding="utf-8")
    errors = repo.check(repo.staged())
    assert len(errors) == 1 and large.name in errors[0]
    repo.git("add", "--", large.name)
    assert repo.check(repo.staged()) == []
    (repo.root / "audit.tmp").write_bytes(large.read_bytes())
    repo.git("add", "-f", "audit.tmp")
    assert repo.check(repo.staged()) == ["已被忽略  audit.tmp"]


def test_push_checks_intermediate_commits_and_not_existing_history(repo: GitHygiene):
    base = repo.git("rev-parse", "HEAD").strip()
    (repo.root / "local.tmp").write_bytes(b"x" * (LIMIT + 1))
    repo.git("add", "-f", "local.tmp")
    repo.git("commit", "-qm", "oversized")
    repo.git("rm", "-q", "local.tmp")
    repo.git("commit", "-qm", "deleted")
    head = repo.git("rev-parse", "HEAD").strip()
    zeros = b"0" * len(head)
    updates = b"refs/heads/a " + head + b" refs/heads/b " + base + b"\n"
    errors = repo.check(repo.outgoing("origin", updates))
    assert len(errors) == 2 and all("local.tmp" in e for e in errors)
    assert not list(repo.outgoing("origin", b"(delete) " + zeros + b" refs/heads/b " + base))
    repo.git("remote", "add", "origin", "unused")
    repo.git("update-ref", "refs/remotes/origin/existing", head.decode())
    assert repo.check(repo.outgoing("origin", updates.replace(base, zeros))) == []
    assert repo.check(repo.outgoing("other", updates.replace(base, zeros))) == errors


def test_tags_pointing_at_objects_without_commits_are_checked(repo: GitHygiene):
    blob = repo.git("hash-object", "-w", "--stdin", data=b"x" * (LIMIT + 1)).strip()
    tree = repo.git("mktree", data=b"100644 blob " + blob + b"\toutput.tmp\n").strip()
    repo.git("tag", "-a", "bad", "-m", "oversize", tree.decode())
    annotated = repo.git("rev-parse", "refs/tags/bad").strip()
    for tip in (blob, tree, annotated):
        update = b"refs/tags/data " + tip + b" refs/tags/data " + b"0" * len(tip) + b"\n"
        errors = repo.check(repo.outgoing("origin", update))
        assert "超限" in errors[0]
        if tip == blob:
            assert "refs/tags/data" in errors[0]
        else:
            assert "已被忽略  output.tmp" in errors


def test_gitlinks_honor_ignore_rules_without_requiring_submodule_objects(repo: GitHygiene):
    assert repo.check([(b"160000", b"1" * 40, b"Pal98/_capture/sdlpal")]) == [
        "已被忽略  Pal98/_capture/sdlpal"
    ]
    assert repo.check([(b"160000", b"2" * 40, b".agents/skills/talkstyle-skill")]) == []


def test_install_does_not_overwrite_another_hook(repo: GitHygiene):
    path = repo.install()
    assert repo.install() == path and path.read_bytes() == HOOK
    path.write_bytes(b"existing hook")
    with pytest.raises(ValueError, match="未覆盖"):
        repo.install()
    assert path.read_bytes() == b"existing hook"
    repo.git("config", "core.hooksPath", "my_hooks")
    with pytest.raises(ValueError, match="core.hooksPath"):
        repo.install()


def test_installed_hook_blocks_forced_cache_in_local_test_repo(repo: GitHygiene):
    tools = repo.root / "tools"
    tools.mkdir()
    shutil.copyfile(Path(__file__).parents[1] / "git_hygiene.py", tools / "git_hygiene.py")
    repo.install()
    remote = repo.root / "local.git"
    repo.git("init", "--bare", "-q", str(remote))
    repo.git("push", "-q", str(remote), "HEAD:refs/heads/check")
    base = repo.git("rev-parse", "HEAD")
    (repo.root / "artifact.tmp").write_text("cache", encoding="utf-8")
    repo.git("add", "-f", "artifact.tmp")
    repo.git("commit", "-qm", "forced")
    result = subprocess.run(["git", "push", str(remote), "HEAD:refs/heads/check"],
                            cwd=repo.root, capture_output=True)
    assert result.returncode != 0 and b"artifact.tmp" in result.stderr
    assert repo.git("--git-dir", str(remote), "rev-parse", "refs/heads/check") == base
