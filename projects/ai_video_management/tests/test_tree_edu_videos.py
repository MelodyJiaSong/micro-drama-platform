"""follow-up 357：左侧导航「教学视频」一节——系列 → 课程表的季 → 期。"""
from __future__ import annotations

from pathlib import Path
import json
from urllib.parse import parse_qs, urlparse

from libs.common.exposed_tree import ExposedTree
from libs.infrastructure.readers.tree__reader import TreeReader

SYLLABUS = """# 课程表

### 第 1 季 · 机器怎么学（2 期）
| 集 | ID | 词 | 一句话 | 前置 |
|---|---|---|---|---|
| 1-1 | t00 ✅ | 什么是 AI | x | 无 |
| 1-2 | t10 | 模型与参数 | x | 1-1 |

### 第 2 季 · 大模型（1 期）
| 集 | ID | 词 | 一句话 | 前置 |
|---|---|---|---|---|
| 2-1 | t05 | 大语言模型 | x | 1-1 |

### 两条观看路线
- 不是一季
"""


def _write(path: Path, text: str = "# x\n") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _edu(root: Path) -> dict:
    sections = TreeReader(ExposedTree(root)).index()["children"]
    assert [s["name"] for s in sections] == ["AI Videos"]
    edu = sections[0]["children"][0]
    assert edu["name"] == "教学视频" and not edu.get("is_drama")
    reader = TreeReader(ExposedTree(root))
    edu["children"] = [reader.branch(child["path"]) for child in edu["children"]]
    return edu


def test_series_lists_seasons_and_episodes_from_the_syllabus(tmp_path: Path) -> None:
    (tmp_path / "ai_videos").mkdir()
    series = tmp_path / "ai_videos/edu_videos/ai_terms"
    _write(series / "README.md", "# AI 高频词（ai_terms）\n")
    _write(series / "课程表.md", SYLLABUS)
    _write(series / "t00_what_is_ai/script.md")
    _write(series / "t00_what_is_ai/preview.json", "{}")
    _write(series / "t00_what_is_ai/storyboard/storyboard.json", "{}")
    _write(series / "t00_what_is_ai/final/t00.mp4", "")
    _write(series / "t10_model_params/script.md")
    _write(series / "t99_extra/script.md")
    _write(tmp_path / "ai_videos/edu_videos/_shared/style.md")

    edu = _edu(tmp_path)
    assert [s["display_name"] for s in edu["children"]] == ["AI 高频词"]
    node = edu["children"][0]
    assert node["navigation_href"] == "/file/ai_videos%2Fedu_videos%2Fai_terms%2F%E8%AF%BE%E7%A8%8B%E8%A1%A8.md"
    labels = [c["display_name"] for c in node["children"]]
    assert labels == ["课程表", "系列说明", "第 1 季 · 机器怎么学（2 期）", "第 2 季 · 大模型（1 期）", "未排进课程表"]
    s1 = node["children"][2]["children"]
    assert [e["display_name"] for e in s1] == ["1-1 什么是 AI ✅", "1-2 模型与参数 · 制作中"]
    assert s1[0]["navigation_href"] == "/episode-preview?path=ai_videos%2Fedu_videos%2Fai_terms%2Ft00_what_is_ai"
    storyboard = s1[0]["children"][0]
    assert storyboard["display_name"] == "故事板"
    assert storyboard["navigation_href"] == "/storyboard-preview?path=ai_videos%2Fedu_videos%2Fai_terms%2Ft00_what_is_ai"
    assert [f["path"] for f in s1[0]["children"]] == ["ai_videos/edu_videos/ai_terms/syllabus/1-1/storyboard",
                                                      "ai_videos/edu_videos/ai_terms/t00_what_is_ai/script.md",
                                                      "ai_videos/edu_videos/ai_terms/t00_what_is_ai/_internal"]
    assert [f["path"] for f in s1[0]["children"][-1]["children"]] == [
        "ai_videos/edu_videos/ai_terms/t00_what_is_ai/preview.json"]
    assert "navigation_href" not in s1[1]
    assert all(child["name"] != "storyboard" for child in s1[1]["children"])
    planned = node["children"][3]["children"][0]
    assert planned["display_name"] == "2-1 大语言模型 · 规划" and planned["children"] == []
    assert planned["navigation_href"] == node["navigation_href"] + "?ep=2-1"
    paths = [e["path"] for e in s1] + [planned["path"]]
    assert len(set(paths)) == len(paths)   # 虚拟路径不撞
    assert node["children"][4]["children"][0]["name"] == "t99_extra"


def test_series_without_syllabus_lists_topic_folders(tmp_path: Path) -> None:
    (tmp_path / "ai_videos").mkdir()
    _write(tmp_path / "ai_videos/edu_videos/linear_algebra/README.md", "# 线性代数（linear_algebra）\n")
    _write(tmp_path / "ai_videos/edu_videos/linear_algebra/t03_matrix/script.md")
    node = _edu(tmp_path)["children"][0]
    assert node["display_name"] == "线性代数" and "navigation_href" not in node
    assert [c["display_name"] for c in node["children"]] == ["系列说明", "t03_matrix · 制作中"]


def test_no_edu_videos_no_section(tmp_path: Path) -> None:
    (tmp_path / "ai_videos").mkdir()
    assert [s["name"] for s in TreeReader(ExposedTree(tmp_path)).index()["children"]] == ["AI Videos"]


def test_standalone_topics_have_titles_and_direct_document_links(tmp_path: Path) -> None:
    series = tmp_path / "ai_videos/edu_videos/data_history"
    _write(series / "README.md", "# 数据如何记住变化\n")
    _write(series / "课程表.md", """# 主题列表
| 主题 | 内容 |
|---|---|
| [SCD1：直接覆盖](scd1.md) | 当前值 |
| [SCD2：保留历史](scd2.md) | 版本 |
""")
    _write(series / "scd1.md")
    _write(series / "scd2.md")
    _write(series / "research.md")
    node = _edu(tmp_path)["children"][0]
    assert [c["display_name"] for c in node["children"]] == [
        "主题列表", "系列说明", "SCD1：直接覆盖", "SCD2：保留历史"]
    assert [c["path"] for c in node["children"][-2:]] == [
        "ai_videos/edu_videos/data_history/scd1.md", "ai_videos/edu_videos/data_history/scd2.md"]
    assert all(c["type"] == "file" for c in node["children"])


def test_standalone_topics_ignore_missing_or_nonlocal_documents(tmp_path: Path) -> None:
    series = tmp_path / "ai_videos/edu_videos/data_history"
    _write(series / "README.md", "# 数据历史\n")
    _write(series / "课程表.md", """| 主题 | 内容 |
| [越界](../private.md) | |
| [外链](https://example.com/file.md) | |
| [未创建](missing.md) | |
| [脚本](script.py) | |
""")
    _write(series.parent / "private.md")
    _write(series / "script.py")
    assert TreeReader(ExposedTree(tmp_path))._edu_standalone_topics(series / "课程表.md") == []


def test_standalone_production_topic_is_listed_once_without_internal_number(tmp_path: Path) -> None:
    series = tmp_path / "ai_videos/edu_videos/data_history"
    _write(series / "README.md", "# 数据如何记住变化\n")
    _write(series / "课程表.md", "| [SCD1 与 SCD2](t01_scd_quant.md) | 模拟交易 |\n")
    _write(series / "t01_scd_quant.md")
    _write(series / "t01_scd_quant/script.md")
    _write(series / "t01_scd_quant/storyboard/storyboard.json", "{}")
    node = _edu(tmp_path)["children"][0]
    topics = [c for c in node["children"] if c["type"] == "directory"]
    assert len(topics) == 1 and topics[0]["display_name"] == "SCD1 与 SCD2"
    assert topics[0]["navigation_href"].endswith("t01_scd_quant.md")
    assert topics[0]["children"][0]["display_name"] == "故事板"
    _write(series / "t01_scd_quant/preview.json", "{}")
    topic = _edu(tmp_path)["children"][0]["children"][-1]
    assert topic["display_name"] == "SCD1 与 SCD2"
    assert topic["navigation_href"] == "/episode-preview?path=ai_videos%2Fedu_videos%2Fdata_history%2Ft01_scd_quant"


def test_film_scenes_and_shots_link_to_the_same_episode_positions(tmp_path: Path) -> None:
    topic = tmp_path / "ai_videos/edu_videos/tansuo/t11_artery"
    _write(topic / "preview.json", json.dumps({
        "chapters": [{"id": "s1", "title": "医院", "t": 0}, {"id": "s2", "title": "血管", "t": 12}],
        "items": [{"t": 0, "end": 12, "title": "V01 · 提问", "chapter": "s1"},
                  {"t": 12, "end": 20, "title": "V04 · 红细胞", "chapter": "s2"},
                  {"t": 20, "end": 30, "title": "V06 · 运输", "chapter": "s2"}],
    }))
    _write(topic / "storyboard/storyboard.json", json.dumps({"scenes": [{"shots": [
        {"id": "V06", "image": {"path": "ai_videos/edu_videos/tansuo/t11_artery/frame.png"},
         "framePrompt": "../../private.txt"},
    ]}]}))
    _write(topic / "frame.png", "")
    episode = _edu(tmp_path)["children"][0]["children"][0]
    scenes = [node for node in episode["children"] if node["name"] in {"s1", "s2"}]
    assert [node["display_name"] for node in scenes] == ["Scene 1 · 医院", "Scene 2 · 血管"]
    shot = scenes[1]["children"][1]
    assert shot["display_name"] == "st2 · 运输"
    assert shot["path"].endswith("/scenes/s2/shots/st2")
    assert parse_qs(urlparse(shot["navigation_href"]).query) == {
        "path": ["ai_videos/edu_videos/tansuo/t11_artery"], "scene": ["s2"], "shot": ["st2"],
    }
    assert [material["display_name"] for material in shot["children"]] == ["首帧"]
    assert shot["children"][0]["navigation_href"].endswith("%2Fframe.png")
