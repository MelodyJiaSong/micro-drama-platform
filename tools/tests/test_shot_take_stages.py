"""收取已有任务，保留当时的实际参数。"""
import json
from pathlib import Path

import pytest

from tools import shot_take

PROMPT = "原任务提示词"


@pytest.fixture
def pack(tmp_path, monkeypatch):
    folder = tmp_path / "scenes/ep1_s9/shots/st1"
    folder.mkdir(parents=True)
    monkeypatch.setattr(shot_take, "shot_folder", lambda ep, key: folder)
    monkeypatch.setattr(shot_take, "REPO", tmp_path)
    return folder


def test_direct_submission_is_retired():
    assert not hasattr(shot_take, "submit")
    assert not hasattr(shot_take, "prepare_take")


def test_unbound_recovery_does_not_invent_the_original_prompt(pack, tmp_path):
    (pack / "资料包").mkdir()
    (pack / "资料包/prompt.txt").write_text("unrelated")
    video = tmp_path / "out.mp4"
    video.write_bytes(b"v")
    with pytest.raises(ValueError, match="原任务阶段"):
        shot_take.make_take(tmp_path, "ep1_s9_st1", "abc123456", video, None, None)
    folder = shot_take.make_take(tmp_path, "ep1_s9_st1", "abc123456", video, None, None, meta={"stage": "draft"})
    assert not (folder / "prompt.txt").exists()
    record = json.loads((folder / "generation.json").read_bytes())
    assert record["model"] is None and record["resolution"] is None and record["refs"] == []


def test_the_take_records_its_stage_and_where_a_final_came_from(pack: Path, tmp_path: Path) -> None:
    video = tmp_path / "out.mp4"
    video.write_bytes(b"v")
    meta = {"stage": "final", "resolution": "720p", "from_take": "20261016-100000_aaaa1111"}
    folder = shot_take.make_take(tmp_path, "ep1_s9_st1", "abcdef123456", video, 160, None, (PROMPT, {"refs": []}), meta=meta)
    record = json.loads((folder / "generation.json").read_text(encoding="utf-8"))
    assert folder.parent.name == "renders"
    draft = shot_take.make_take(tmp_path, "ep1_s9_st1", "fedcba654321", video, 40, None, (PROMPT, {"refs": []}),
                                meta={"stage": "draft", "resolution": "480p"})
    assert draft.parent.name == "drafts"      # 草稿单独一个目录（follow-up 266）
    assert record["stage"] == "final" and record["resolution"] == "720p" and record["from_take"] == "20261016-100000_aaaa1111"


def test_polling_a_job_that_was_already_collected_does_not_add_a_second_take(pack: Path, tmp_path: Path, monkeypatch,
                                                                              capsys) -> None:
    (pack / "renders" / "20261103-100054_abcdef12").mkdir(parents=True)   # 别的会话已收进正式条（follow-up 349）
    monkeypatch.setattr(shot_take, "query", lambda *a: pytest.fail("不应再去查询"))
    monkeypatch.setattr("sys.argv", ["shot_take.py", "poll", str(tmp_path), "ep1_s9_st1", "abcdef123456"])
    assert shot_take.main() == 0
    assert "已收过" in capsys.readouterr().out
    assert not (pack / "drafts").exists()
