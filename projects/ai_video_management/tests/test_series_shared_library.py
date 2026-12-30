import json
from pathlib import Path

from libs.common.exposed_tree import ExposedTree
from libs.infrastructure.readers.tree__reader import TreeReader


def test_series_ignores_retired_library_navigation_and_keeps_dramas(tmp_path: Path) -> None:
    series = tmp_path / "ai_videos/xianxia"
    (series / "first_drama").mkdir(parents=True)
    (series / "first_drama/README.md").write_text("# 第一部", encoding="utf-8")
    library = tmp_path / "ai_videos/_shared/xianxia"
    library.mkdir(parents=True)
    (library / "library.json").write_text('{"assets": []}', encoding="utf-8")
    (series / "series.json").write_text(json.dumps({"name_zh": "仙侠", "shared_library": "ai_videos/_shared/xianxia"}), encoding="utf-8")
    node = TreeReader(ExposedTree(tmp_path))._walk_series(series)
    assert node["type"] == "series"
    assert node["display_name"] == "仙侠"
    assert "navigation_href" not in node
    assert not any(c["name"] == "shared_library" for c in node["children"])
    assert node["children"][0]["branch"] and not node["children"][0]["children"]
    member = TreeReader(ExposedTree(tmp_path)).branch("ai_videos/xianxia/first_drama")
    assert member["children"][0]["navigation_href"] == "/asset-library?drama=xianxia%2Ffirst_drama"
    assert (library / "library.json").is_file()
    assert any(c.get("is_drama") and c["name"] == "first_drama" for c in node["children"])


def test_series_does_not_expose_a_library_outside_the_file_sandbox(tmp_path: Path) -> None:
    series = tmp_path / "ai_videos/xianxia"
    series.mkdir(parents=True)
    private = tmp_path / "private"
    private.mkdir()
    (private / "library.json").write_text("{}", encoding="utf-8")
    (series / "series.json").write_text(json.dumps({"name_zh": "仙侠", "shared_library": "private"}), encoding="utf-8")
    node = TreeReader(ExposedTree(tmp_path))._walk_series(series)
    assert "navigation_href" not in node
    assert all(c["name"] != "shared_library" for c in node["children"])


def test_shared_library_metadata_cannot_reintroduce_retired_navigation(tmp_path: Path) -> None:
    series = tmp_path / "ai_videos/xianxia"
    library = tmp_path / "ai_videos/_shared/xianxia"
    series.mkdir(parents=True)
    library.mkdir(parents=True)
    (series / "series.json").write_text(json.dumps({"name_zh": "仙侠", "shared_library": "ai_videos/_shared/xianxia"}), encoding="utf-8")
    (library / "library.json").write_text(json.dumps({
        "assets": [{"id": "TAL001", "name": "护身符"}],
        "navigation": [{"id": "talismans", "name": "符咒", "children": [
            {"id": "protection", "name": "护身与避险", "asset_ids": ["TAL001"]}]}],
    }), encoding="utf-8")
    node = TreeReader(ExposedTree(tmp_path))._walk_series(series)
    assert "navigation_href" not in node
    assert all(n["name"] == "_internal" for n in node["children"])
    reader = TreeReader(ExposedTree(tmp_path))
    for payload in [reader.index(), reader.branch("ai_videos/xianxia")]:
        assert "/assets?" not in json.dumps(payload)
        assert "TAL001" not in json.dumps(payload)
    assert "TAL001" in (library / "library.json").read_text(encoding="utf-8")
