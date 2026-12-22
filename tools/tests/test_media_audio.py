import json
from pathlib import Path

import pytest

import tools.media_audio as media_audio
from tools.media_audio import audio_request_id, retry_for, voice_options


def fake_ffmpeg(*args, **kwargs):
    Path(args[0][-1]).write_bytes(b"converted wav")


def test_voice_options_require_remote_voice_id():
    with pytest.raises(ValueError, match="voice_id"):
        voice_options({"voice": {"reference": "old-local.wav"}})


def test_voice_options_pass_service_catalog_voice():
    assert voice_options({"voice": {"voice_id": "voice-1"}}) == {"voice_id": "voice-1"}


def test_request_id_changes_with_voice():
    first = audio_request_id("remote", "台词", 1, {"voice_id": "voice-1"})
    second = audio_request_id("remote", "台词", 1, {"voice_id": "voice-2"})
    assert first != second
    assert first == audio_request_id("remote", "台词", 1, {"voice_id": "voice-1"})
    assert audio_request_id("remote", "台词", 1, {"voice_id": "voice-1"}, "old-request") != first


def test_retry_for_keeps_independent_line_failures():
    spec = {"retry_of": "legacy-id", "retry_reason": "legacy", "retry_lines": ["line-a"],
            "retry_by_line": {"line-b": {"retry_of": "second-id", "retry_reason": "confirmed failed"}}}
    assert retry_for(spec, "line-a") == ("legacy-id", "legacy")
    assert retry_for(spec, "line-b") == ("second-id", "confirmed failed")
    assert retry_for(spec, "line-c") == (None, None)


def test_run_manifest_submits_remote_voice_without_local_model(tmp_path, monkeypatch):
    class Client:
        def __init__(self):
            self.options = None

        def request(self, method, path):
            return {"default_voice_model": "remote", "models": [{"id": "remote", "available": True}]}

        def generate(self, model, text, options, **kwargs):
            self.options = options
            return {"id": "job-1", "state": "completed"}

        def download(self, job_id, directory):
            audio = directory / "remote.mp3"
            audio.write_bytes(b"remote audio")
            return [str(audio)]

    class Log:
        def invoke(self, *args):
            return args[-1]()

    client = Client()
    monkeypatch.setattr(media_audio, "MediaClient", lambda: client)
    monkeypatch.setattr(media_audio, "RequestLog", lambda path: Log())
    monkeypatch.setattr(media_audio.subprocess, "run", fake_ffmpeg)
    manifest = tmp_path / "gen.json"
    manifest.write_text(json.dumps({"voice": {"voice_id": "voice-1"},
        "items": [{"id": "line-1", "text": "台词", "seeds": [1]}]}), encoding="utf-8")

    (tmp_path / "line-1_s1.wav").write_bytes(b"old local audio")
    media_audio.run_manifest(manifest, [])

    assert client.options == {"voice_id": "voice-1"}
    assert (tmp_path / "line-1_s1.mp3").is_file()
    record = media_audio.LineRecords(tmp_path).get("line-1_s1.json")
    assert record["model"] == "remote" and record["voice_id"] == "voice-1"
    assert record["sha256"]


def test_unknown_without_artifact_retries_once_with_new_id(tmp_path, monkeypatch):
    class Client:
        def __init__(self):
            self.request_ids = []

        def request(self, method, path):
            if path == "/v1/models":
                return {"default_voice_model": "remote", "models": [{"id": "remote", "available": True}]}
            return {"id": self.request_ids[0], "state": "unknown", "artifacts": []}

        def generate(self, model, text, options, **kwargs):
            request_id = kwargs["request_id"]
            self.request_ids.append(request_id)
            return {"id": request_id, "state": "completed" if len(self.request_ids) == 2 else "unknown", "artifacts": []}

        def download(self, job_id, directory):
            audio = directory / "remote.mp3"
            audio.write_bytes(b"remote audio")
            return [str(audio)]

    class Log:
        def invoke(self, *args):
            return args[-1]()

    client = Client()
    monkeypatch.setattr(media_audio, "MediaClient", lambda: client)
    monkeypatch.setattr(media_audio, "RequestLog", lambda path: Log())
    monkeypatch.setattr(media_audio.subprocess, "run", fake_ffmpeg)
    manifest = tmp_path / "gen.json"
    manifest.write_text(json.dumps({"voice": {"voice_id": "voice-1"},
        "items": [{"id": "line-1", "text": "台词", "seeds": [1]}]}), encoding="utf-8")

    media_audio.run_manifest(manifest, [])

    assert len(client.request_ids) == 2
    assert client.request_ids[0] != client.request_ids[1]


def test_review_rejection_uses_eleven_and_its_own_voice(tmp_path, monkeypatch):
    class Client:
        def __init__(self):
            self.model = None
            self.options = None

        def request(self, method, path):
            return {"default_voice_model": "seed_audio", "review_fallback_voice_model": "eleven_v4",
                    "models": [{"id": "seed_audio", "available": True}, {"id": "eleven_v4", "available": True}]}

        def generate(self, model, text, options, **kwargs):
            self.model, self.options = model, options
            return {"id": "job-review", "state": "completed"}

        def download(self, job_id, directory):
            audio = directory / "remote.mp3"
            audio.write_bytes(b"review audio")
            return [str(audio)]

    class Log:
        def invoke(self, *args):
            return args[-1]()

    client = Client()
    monkeypatch.setattr(media_audio, "MediaClient", lambda: client)
    monkeypatch.setattr(media_audio, "RequestLog", lambda path: Log())
    monkeypatch.setattr(media_audio.subprocess, "run", fake_ffmpeg)
    manifest = tmp_path / "gen.json"
    manifest.write_text(json.dumps({"review_rejected": True,
        "voice": {"voice_id": "jimeng-voice", "review_voice_id": "eleven-voice"},
        "items": [{"id": "line-1", "text": "台词", "attempts": [1]}]}), encoding="utf-8")

    media_audio.run_manifest(manifest, [])

    assert client.model == "eleven_v4"
    assert client.options == {"voice_id": "eleven-voice"}


def test_run_manifest_skips_only_matching_remote_text(tmp_path, monkeypatch):
    class Client:
        def __init__(self):
            self.calls = 0

        def request(self, method, path):
            return {"default_voice_model": "remote", "models": [{"id": "remote", "available": True}]}

        def generate(self, model, text, options, **kwargs):
            self.calls += 1
            return {"id": f"job-{self.calls}", "state": "completed"}

        def download(self, job_id, directory):
            audio = directory / "remote.mp3"
            audio.write_bytes(b"remote audio")
            return [str(audio)]

    class Log:
        def invoke(self, *args):
            return args[-1]()

    client = Client()
    monkeypatch.setattr(media_audio, "MediaClient", lambda: client)
    monkeypatch.setattr(media_audio, "RequestLog", lambda path: Log())
    monkeypatch.setattr(media_audio.subprocess, "run", fake_ffmpeg)
    wav = tmp_path / "line-1_s1.wav"
    wav.write_bytes(b"old remote audio")
    media_audio.LineRecords(tmp_path).put("line-1_s1.json", {"text": "旧台词", "model": "remote", "voice_id": "voice-1",
        "sha256": media_audio.hashlib.sha256(wav.read_bytes()).hexdigest()})
    manifest = tmp_path / "gen.json"
    manifest.write_text(json.dumps({"voice": {"voice_id": "voice-1"}, "generation": {"model": "remote"},
        "items": [{"id": "line-1", "text": "新台词", "seeds": [1]}]}), encoding="utf-8")

    media_audio.run_manifest(manifest, [])
    assert client.calls == 1
    media_audio.run_manifest(manifest, [])
    assert client.calls == 1
