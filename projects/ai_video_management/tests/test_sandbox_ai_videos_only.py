"""The sandbox exposes only `ai_videos/`, including its teaching category (follow-ups 233 / 339).

`downloaded_novels/` and `my_novel/` were admitted by follow-ups 096 / 113 for
the novel browsing, which went with the old pipeline; their data stays on disk
but is no longer reachable through the API or listed in the tree.
"""
from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from libs.common.exposed_tree import ExposedTree
from libs.common.origin import BoundOrigin
from libs.common.repo_root import RepoRoot
from libs.common.safe_resolve import SafeResolver
from tests.conftest import make_app

NOVEL_FILES = ("my_novel/feng_shou_lu/README.md", "downloaded_novels/xianxia/fanren/ch001.md")


def _repo(tmp_path: Path) -> Path:
    for rel in ("ai_videos/demo/README.md", *NOVEL_FILES):
        path = tmp_path / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# x\n", encoding="utf-8")
    return tmp_path


def test_novel_roots_are_outside_the_sandbox(tmp_path: Path) -> None:
    root = _repo(tmp_path)
    exposed, resolver = ExposedTree(root), SafeResolver(root)
    assert exposed.is_inside("ai_videos/demo/README.md")
    assert resolver.resolve("ai_videos/demo/README.md") is not None
    for rel in NOVEL_FILES:
        assert not exposed.is_inside(rel), rel
        assert resolver.resolve(rel) is None, rel


def test_api_serves_ai_videos_and_404s_the_novel_roots(tmp_path: Path) -> None:
    app = make_app(RepoRoot(path=_repo(tmp_path)), BoundOrigin(host="127.0.0.1", port=8766), serve_static=False)
    with TestClient(app) as client:
        assert client.get("/api/file", params={"path": "ai_videos/demo/README.md"}).status_code == 200
        for rel in NOVEL_FILES:
            assert client.get("/api/file", params={"path": rel}).status_code == 404, rel
        sections = client.get("/api/tree/index").json()["children"]
    assert [s["name"] for s in sections] == ["AI Videos"]


def test_edu_videos_is_readable_for_the_preview_page(tmp_path: Path) -> None:
    """follow-up 339：教学视频 `ai_videos/edu_videos/` 可读（单集预览页成片模式），仓库其他目录照旧不开放。"""
    root = _repo(tmp_path)
    (root / "ai_videos/edu_videos/ai_terms/t01_x").mkdir(parents=True)
    (root / "ai_videos/edu_videos/ai_terms/t01_x/preview.json").write_text('{"video": "x.mp4"}', encoding="utf-8")
    (root / "specs").mkdir()
    (root / "specs/secret.md").write_text("# no\n", encoding="utf-8")
    app = make_app(RepoRoot(path=root), BoundOrigin(host="127.0.0.1", port=8766), serve_static=False)
    with TestClient(app) as client:
        assert client.get("/api/file", params={"path": "ai_videos/edu_videos/ai_terms/t01_x/preview.json"}).status_code == 200
        assert client.get("/api/file", params={"path": "specs/secret.md"}).status_code == 404


@pytest.mark.parametrize("owner_scope", [False, True])
def test_archive_reader_in_a_clean_checkout_without_original_directories(tmp_path, owner_scope):
    from libs.domain.errors.file__error import FileNotInSandboxError
    from libs.infrastructure.readers.file__reader import FileReader
    from tools.internal_archive import InternalArchive

    root = tmp_path / "ai_videos/demo"
    source = root / "old/task/receipt.json"
    source.parent.mkdir(parents=True)
    source.write_bytes(b'{"id": 9}\r\n')
    archive = (root / "_internal" if owner_scope else root) / "archive.jsonl"
    InternalArchive.pack(root, archive, [source])
    source.unlink()
    source.parent.rmdir()
    source.parent.parent.rmdir()

    resolver = SafeResolver(tmp_path)
    reader = FileReader(ExposedTree(tmp_path), resolver)
    rel = source.relative_to(tmp_path).as_posix()
    assert resolver.resolve(rel) is None
    assert reader.read(rel).content == '{"id": 9}\r\n'
    assert not source.parent.exists()
    for invalid in ("ai_videos/demo/old/task/unknown.json", "ai_videos/demo/../demo/old/task/receipt.json",
                    "ai_videos/demo/_internal/old/task/receipt.json", ".audit/old/task/receipt.json"):
        with pytest.raises(FileNotInSandboxError):
            reader.read(invalid)
