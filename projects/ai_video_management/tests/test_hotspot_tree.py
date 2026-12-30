from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import quote

from libs.common.exposed_tree import ExposedTree
from libs.common.hotspot_tracking import HOTSPOT_CONFIG_FILE, HOTSPOT_MODULES, HOTSPOT_WORKFLOW
from libs.infrastructure.readers.tree__reader import TreeReader


def write(path: Path, content: str = "{}") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def series_node(root: Path) -> dict:
    return TreeReader(ExposedTree(root)).branch("ai_videos/edu_videos/hotspots")


def test_single_daily_research_is_overwritten_at_a_stable_visible_path(tmp_path: Path) -> None:
    series = tmp_path / "ai_videos/edu_videos/hotspots"
    write(series / HOTSPOT_CONFIG_FILE, json.dumps({"workflow": HOTSPOT_WORKFLOW}))
    report_file = series / "2026-11-28/01_research/report.md"
    write(report_file, "# first run")
    write(report_file, "# consolidated second run")
    write(series / "2026-11-28/01_research/search_log.jsonl", "{}\n")
    write(series / "2026-11-27/01_research/topics.json")
    write(series / "2026-02-30/01_research/invalid.md")
    node = series_node(tmp_path)
    assert [day["name"] for day in node["children"]] == ["2026-11-28", "2026-11-27"]
    day = node["children"][0]
    assert [module["name"] for module in day["children"]] == [m[0] for m in HOTSPOT_MODULES]
    research = day["children"][0]
    assert [file["name"] for file in research["children"]] == ["report.md", "_internal"]
    assert [file["name"] for file in research["children"][1]["children"]] == ["search_log.jsonl"]
    assert report_file.read_text(encoding="utf-8") == "# consolidated second run"
    report = research["children"][0]
    assert report["name"] == "report.md"
    assert report["navigation_href"] == "/file/" + quote(report["path"], safe="")
    assert [module["children"] for module in day["children"][1:]] == [[], []]


def test_production_runtime_is_grouped_but_retains_real_file_navigation(tmp_path: Path) -> None:
    series = tmp_path / "ai_videos/edu_videos/hotspots"
    write(series / HOTSPOT_CONFIG_FILE, json.dumps({"workflow": HOTSPOT_WORKFLOW}))
    topic = series / "2026-11-28/03_production/t04_car_ai"
    write(topic / "production/state.json", '{"module":3}')
    write(topic / "README.md", "# human summary")
    write(topic / "claims.json")
    write(topic / "audio_preview.json")
    write(topic / "reviews/report.md", "# technical review")
    write(topic / "assets/reference.png")
    modules = series_node(tmp_path)["children"][0]["children"]
    node = next(m for m in modules if m["name"] == "03_production")["children"][0]
    names = {child["name"] for child in node["children"]}
    assert "README.md" in names and "assets" in names
    assert not names & {"claims.json", "audio_preview.json", "reviews"}
    internal = next(c for c in node["children"] if c["name"] == "_internal")
    runtime = next(c for c in internal["children"] if c["name"] == "_runtime")
    claims = next(c for c in runtime["children"] if c["name"] == "claims.json")
    actual = (topic / "claims.json").relative_to(tmp_path).as_posix()
    assert claims["path"] == actual
    assert claims["navigation_href"] == "/file/" + quote(actual, safe="")
    assert (topic / "claims.json").is_file()


def test_existing_episodes_keep_media_urls_and_show_research_under_module_two(tmp_path: Path) -> None:
    series = tmp_path / "ai_videos/edu_videos/hotspots"
    write(series / HOTSPOT_CONFIG_FILE, json.dumps({"workflow": HOTSPOT_WORKFLOW, "episode_dates": {
        "t01_news": "2026-11-21", "t02_other": "2026-11-21"}}))
    write(series / "t01_news/preview.json")
    write(series / "t01_news/script.md", "# script")
    write(series / "t01_news/claims.json")
    write(series / "t01_news/research/dossier.md", "# dossier")
    write(series / "t01_news/final/movie.mp4", "video")
    write(series / "t02_other/script.md", "# second")
    day = series_node(tmp_path)["children"][0]
    research, production = day["children"][1:]
    assert [episode["name"] for episode in research["children"]] == ["t01_news", "t02_other"]
    reader = TreeReader(ExposedTree(tmp_path))
    folder = research["children"][0]["children"][0]
    assert folder["lazy"] and not folder["children"]
    assert reader.subtree(folder["path"])["children"][0]["name"] == "dossier.md"
    assert research["children"][0]["children"][1]["children"][0]["name"] == "claims.json"
    episode = production["children"][0]
    assert episode["navigation_href"] == "/episode-preview?path=ai_videos%2Fedu_videos%2Fhotspots%2Ft01_news"
    assert "claims.json" not in [file["name"] for file in episode["children"]]
    final = next(child for child in episode["children"] if child["name"] == "final")
    assert final["lazy"] and not final["children"]
    assert reader.subtree(final["path"])["children"][0]["path"] == "ai_videos/edu_videos/hotspots/t01_news/final/movie.mp4"


def test_new_module_two_topic_is_a_physical_subfolder_separate_from_production(tmp_path: Path) -> None:
    series = tmp_path / "ai_videos/edu_videos/hotspots"
    write(series / HOTSPOT_CONFIG_FILE, json.dumps({"workflow": HOTSPOT_WORKFLOW}))
    topic = series / "2026-11-28/02_topic/t04_car_ai"
    write(topic / "selection.json")
    write(topic / "research/handoff.md", "# independent module two")
    modules = series_node(tmp_path)["children"][0]["children"]
    assert modules[0]["children"] == []
    assert modules[2]["children"] == []
    assert [node["name"] for node in modules[1]["children"]] == ["t04_car_ai"]
    folder = modules[1]["children"][0]
    research = next(node for node in folder["children"] if node["name"] == "research")
    assert research["lazy"] is True and research["children"] == []
    research = TreeReader(ExposedTree(tmp_path)).subtree(research["path"])
    handoff = research["children"][0]
    assert handoff["path"] == "ai_videos/edu_videos/hotspots/2026-11-28/02_topic/t04_car_ai/research/handoff.md"
    assert handoff["navigation_href"] == "/file/" + quote(handoff["path"], safe="")


def test_reader_pages_and_materials_precede_separate_internal_records(tmp_path: Path) -> None:
    series = tmp_path / "ai_videos/edu_videos/hotspots"
    write(series / HOTSPOT_CONFIG_FILE, json.dumps({"workflow": HOTSPOT_WORKFLOW}))
    day = series / "2026-11-29"
    write(day / "01_research/report.md", "# reader highlights")
    write(day / "01_research/_internal/topics.json")
    topic = day / "02_topic/t05_news"
    write(topic / "01_topic.md", "# two selling points")
    write(topic / "02_review.md", "# cold audience verdict")
    write(topic / "assets/source/01_point/photo.png", "image")
    write(topic / "_internal/selection.json")
    write(topic / "_internal/research/audience_review/r01/first_impression.json")
    modules = series_node(tmp_path)["children"][0]["children"]
    scan = modules[0]["children"]
    assert [node["name"] for node in scan] == ["report.md", "_internal"]
    assert scan[-1]["display_name"] == "_internal · 内部资料（无需阅读）"
    folder = modules[1]["children"][0]
    assert [node["name"] for node in folder["children"]] == ["01_topic.md", "02_review.md", "assets", "_internal"]
    assert all(node["name"].endswith(".md") for node in folder["children"][:2])
    assets = folder["children"][2]
    assert assets["lazy"] is True and assets["children"] == []
    assets = TreeReader(ExposedTree(tmp_path)).subtree(assets["path"], depth=None)
    image = assets["children"][0]["children"][0]["children"][0]
    assert image["navigation_href"] == "/file/" + quote(image["path"], safe="")
    assert image["path"].endswith("assets/source/01_point/photo.png")


def test_unknown_dates_are_visible_and_untrusted_paths_cannot_add_topics(tmp_path: Path) -> None:
    series = tmp_path / "ai_videos/edu_videos/hotspots"
    write(series / HOTSPOT_CONFIG_FILE, json.dumps({"workflow": HOTSPOT_WORKFLOW, "episode_dates": {
        "t01_news": "2026-02-30", "../../private": "2026-11-28"}}))
    write(series / "t01_news/script.md", "# script")
    write(series / "t02_news/script.md", "# script")
    day = series_node(tmp_path)["children"][0]
    assert day["display_name"] == "日期未登记"
    assert len(day["children"][2]["children"]) == 2
    assert "private" not in json.dumps(day)


def test_scan_symlinks_and_excluded_directories_are_not_exposed(tmp_path: Path) -> None:
    series = tmp_path / "ai_videos/edu_videos/hotspots"
    write(series / HOTSPOT_CONFIG_FILE, json.dumps({"workflow": HOTSPOT_WORKFLOW}))
    scan = series / "2026-11-28/01_research/090000"
    write(scan / "node_modules/hidden.md")
    write(scan / "report.md", "# visible")
    outside = tmp_path / "private.md"
    write(outside, "secret")
    try:
        (scan / "external.md").symlink_to(outside)
    except OSError:
        pass
    folder = series_node(tmp_path)["children"][0]["children"][0]["children"][0]
    files = TreeReader(ExposedTree(tmp_path)).subtree(folder["path"])["children"]
    assert [file["name"] for file in files] == ["report.md"]
