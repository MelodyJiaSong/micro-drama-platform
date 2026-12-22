import json
from pathlib import Path
import pytest

import tools.audio_preview as audio_preview
from tools.audio_preview import display, generation_spec, layout, line_id, spoken, voice_for


def test_display_and_spoken_use_the_two_sides_of_pronunciation_markup():
    text = "这堵墙叫{栅极|珊极}。（作者备注）"
    assert display(text) == "这堵墙叫栅极。"
    assert spoken({"say": {"珊极": "山极"}}, text) == "这堵墙叫山极。"


def test_layout_splits_long_source_shot_and_keeps_pause():
    spec = {
        "defaults": {"split": True, "max": 15},
        "scenes": [{"id": "s1", "shots": [{"id": "s1", "lines": [
            {"speaker": "林工", "text": "第一句", "pause": 1},
            {"speaker": "林工", "text": "第二句"},
        ]}]}],
    }
    takes = {}
    for text, seconds in (("第一句", 9.0), ("第二句", 9.0)):
        takes[line_id("林工", text)] = {"seconds": seconds, "wav": "unused.wav", "cer": 0}

    shots, total = layout(spec, takes)

    assert [s["id"] for s in shots] == ["s1-1", "s1-2"]
    assert all(not s["over_max"] for s in shots)
    assert shots[0]["duration"] == 12
    assert total == sum(s["duration"] for s in shots)


def test_generation_spec_preserves_retry_registry_across_unrelated_batches():
    previous = {"retry_of": "old-id", "retry_reason": "confirmed missing", "retry_lines": ["line-a"],
                "retry_by_line": {"line-a": {"retry_of": "old-id", "retry_reason": "confirmed missing"}}}
    voice = {"voice_id": "remote-voice"}
    retry = generation_spec(voice, [{"id": "line-a", "text": "same", "seeds": [1]}], previous)
    assert retry["retry_of"] == "old-id"
    assert retry["retry_lines"] == ["line-a"]
    later = generation_spec(voice, [{"id": "line-b", "text": "new", "seeds": [1]}], retry)
    assert later["retry_of"] == "old-id"
    assert later["retry_lines"] == ["line-a"]
    assert later["retry_by_line"] == previous["retry_by_line"]
    assert later["items"][0]["id"] == "line-b"


def test_voice_for_requires_remote_voice_id():
    with pytest.raises(SystemExit, match="voice_id"):
        voice_for({"voices": {"林": {"reference": "old-local.wav"}}}, "林")
    assert voice_for({"voices": {"林": {"voice_id": "remote-voice"}}}, "林")["voice_id"] == "remote-voice"


def test_generation_spec_carries_remote_voice():
    spec = generation_spec({"voice_id": "remote-voice"}, [], {})
    assert spec["voice"] == {"voice_id": "remote-voice"}


def preview_case(tmp_path, monkeypatch, take):
    spec = {"generation": {"model": "remote"}, "voices": {"林": {"voice_id": "voice-1"}},
            "scenes": [{"id": "s1", "shots": [{"id": "st1", "lines": [{"speaker": "林", "text": "hello"}]}]}]}
    out = tmp_path / "audio"
    vdir = out / "lines" / audio_preview.slug("林")
    vdir.mkdir(parents=True)
    key = line_id("林", "hello")
    wav = vdir / f"{key}_s1.wav"
    wav.write_bytes(b"old")
    monkeypatch.setattr(audio_preview, "REPO", tmp_path)
    take = {"wav": audio_preview.rel(wav), "attempt": 1, "seed": 1, "tried": [1],
            "speaker": "林", "text": "hello", "voice_id": "voice-1", **take}
    (out / "lines" / "takes.json").write_text(json.dumps({key: take}), encoding="utf-8")
    monkeypatch.setattr(audio_preview, "current_generation", lambda spec, out: dict(spec["generation"]))
    monkeypatch.setattr(audio_preview, "trimmed", lambda path: [0] * audio_preview.SR)
    return spec, out, key, wav


def test_model_change_invalidates_existing_take(tmp_path, monkeypatch):
    spec, out, key, wav = preview_case(tmp_path, monkeypatch, {"model": "old", "cer": 0, "heard": "hello"})
    calls = []

    def generate(*args, **kwargs):
        calls.append(args)
        spec = json.loads(Path(args[0][2]).read_text(encoding="utf-8"))
        for item in spec["items"]:
            (Path(args[0][2]).parent / f"{item['id']}_s1.wav").write_bytes(b"new")

    monkeypatch.setattr(audio_preview.subprocess, "run", generate)
    takes = audio_preview.synthesize(spec, out, "en", False)
    assert calls and takes[key]["model"] == "remote"
    assert takes[key]["cer"] is None and takes[key]["qa_status"] == "not_run_no_remote_asr"


def test_force_qa_does_not_use_local_asr_or_regenerate(tmp_path, monkeypatch):
    spec, out, key, wav = preview_case(tmp_path, monkeypatch,
        {"model": "remote", "cer": 0, "heard": "hello", "qa_status": "passed"})
    monkeypatch.setattr(audio_preview.subprocess, "run", lambda *args: (_ for _ in ()).throw(AssertionError("generated")))
    takes = audio_preview.synthesize(spec, out, "en", True)
    assert takes[key]["cer"] is None and takes[key]["heard"] == ""
    assert takes[key]["qa_status"] == "not_run_no_remote_asr"


def test_error_history_does_not_trigger_local_asr_or_regeneration(tmp_path, monkeypatch):
    spec, out, key, wav = preview_case(tmp_path, monkeypatch,
        {"model": "remote", "cer": 1, "heard": "bad", "qa_status": "retry_needed"})
    monkeypatch.setattr(audio_preview.subprocess, "run", lambda *args: (_ for _ in ()).throw(AssertionError("generated")))
    takes = audio_preview.synthesize(spec, out, "en", False)
    assert takes[key]["attempt"] == 1 and takes[key]["cer"] is None
    assert takes[key]["qa_status"] == "not_run_no_remote_asr"


def test_model_max_seconds_reads_current_workflow(tmp_path, monkeypatch):
    drama = tmp_path / "demo"
    drama.mkdir()
    (drama / "workflow.json").write_text(json.dumps({"prompt": {"model": "seedance2.5"}}), encoding="utf-8")
    monkeypatch.setattr(audio_preview, "REPO", tmp_path)
    assert audio_preview.model_max_seconds({"path": "demo/episodes/ep01"}) == 30


def test_build_carries_local_shot_video_into_audio_preview(tmp_path, monkeypatch):
    spec = {
        "path": "topic", "lang": "en", "defaults": {"max": 15},
        "voices": {"Lin": {"voice_id": "voice-1"}},
        "scenes": [{"id": "s1", "shots": [{
            "id": "st1", "title": "Working chip", "image": "topic/board.png", "video": "topic/chip.mp4",
            "lines": [{"speaker": "Lin", "text": "hello"}],
        }]}],
    }
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps(spec), encoding="utf-8")
    monkeypatch.setattr(audio_preview, "REPO", tmp_path)
    monkeypatch.setattr("tools.character_dialogue.CharacterDialogueReview.require_pass", lambda self, spec: None)
    takes = {line_id("Lin", "hello"): {"seconds": 2, "wav": "unused.wav", "cer": 0}}
    monkeypatch.setattr(audio_preview, "synthesize", lambda *args: takes)

    def mix(shots, total, out):
        audio = out / "preview.m4a"
        audio.write_bytes(b"audio")
        return audio

    monkeypatch.setattr(audio_preview, "mix", mix)
    audio_preview.build(manifest, "en", False)
    preview = json.loads((tmp_path / "topic" / "audio_preview.en.json").read_text(encoding="utf-8"))
    assert preview["items"][0]["image"] == "topic/board.png"
    assert preview["items"][0]["video"] == "topic/chip.mp4"
