"""Single audio-generation client for media_generation_service."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import time
import uuid
from pathlib import Path

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.media_client import MediaClient
from tools.service_request import RequestLog

AUTHORIZATION = "用户要求所有声音环节经media_generation_service，不使用本地GPU或本地模型；无远程ASR时记为未做"


class LineRecords:
    def __init__(self, folder: Path) -> None:
        self.path = folder / "_internal" / "records.json"
        self.records = self._load()

    def _load(self) -> dict[str, dict]:
        if not self.path.is_file():
            return {}
        data = json.loads(self.path.read_text(encoding="utf-8"))
        return data["records"]

    def get(self, name: str) -> dict:
        return self.records.get(name, {})

    def put(self, name: str, record: dict) -> None:
        self.records[name] = record
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(".tmp")
        temporary.write_text(json.dumps({"schema_version": 1, "records": self.records}, ensure_ascii=False), encoding="utf-8")
        temporary.replace(self.path)


def voice_options(spec: dict, review_rejected: bool = False) -> dict[str, str]:
    key = "review_voice_id" if review_rejected else "voice_id"
    voice_id = str(spec.get("voice", {}).get(key, "")).strip()
    if not voice_id:
        raise ValueError(f"缺远程音色 {key}；审查打回后的 ElevenLabs 配音不能使用即梦音色 ID")
    return {"voice_id": voice_id}


def audio_request_id(model: str, text: str, attempt: int, options: dict[str, str], retry_of: str | None = None) -> str:
    identity = json.dumps([model, text, attempt, options] + ([retry_of] if retry_of else []), ensure_ascii=False, sort_keys=True)
    return str(uuid.uuid5(uuid.NAMESPACE_URL, hashlib.sha256(identity.encode()).hexdigest()))


def retry_for(spec: dict, item_id: str) -> tuple[str | None, str | None]:
    entry = spec.get("retry_by_line", {}).get(item_id, {})
    if entry:
        return entry.get("retry_of"), entry.get("retry_reason")
    if item_id in set(spec.get("retry_lines", [])):
        return spec.get("retry_of"), spec.get("retry_reason")
    return None, None


def run_manifest(manifest: Path, ids: list[str]) -> None:
    from tools.hotspot_review_gate import HotspotReviewGate
    HotspotReviewGate().check(manifest, 'pre_audio')
    spec = json.loads(manifest.read_text(encoding="utf-8-sig"))
    HotspotReviewGate().check_speech(manifest, spec)
    selected = set(ids)
    client = MediaClient()
    log = RequestLog(manifest.parent)
    catalog = log.invoke("media_generation_service", "GET /v1/models", {},
                         lambda: client.request("GET", "/v1/models"))
    generation = spec.get("generation", {})
    review_rejected = bool(spec.get("review_rejected") or generation.get("review_rejected"))
    model = generation.get("model") or catalog["review_fallback_voice_model" if review_rejected else "default_voice_model"]
    options = generation.get("options", {})
    definition = next((item for item in catalog["models"] if item["id"] == model), None)
    records = LineRecords(manifest.parent)
    if not definition or not definition.get("available"):
        raise RuntimeError(f"当前配音模型不可用：{model}")
    if not options:
        options = voice_options(spec, review_rejected)
    for item in spec["items"]:
        if selected and item["id"] not in selected:
            continue
        for attempt in item.get("attempts", item.get("seeds", [1])):
            wav = manifest.parent / f"{item['id']}_s{attempt}.wav"
            previous = records.get(wav.with_suffix(".json").name)
            same_remote = (spec.get("generation", {}).get("model") in (None, model)
                           and previous.get("text") == item["text"] and previous.get("model") == model
                           and previous.get("voice_id") == options.get("voice_id")
                           and ("options" not in previous or previous["options"] == options)
                           and previous.get("sha256") == hashlib.sha256(wav.read_bytes()).hexdigest() if wav.exists() else False)
            if same_remote:
                continue
            retry_of, retry_reason = retry_for(spec, item["id"])
            while True:
                request_id = audio_request_id(model, item["text"], attempt, options, retry_of)
                request = {"model": model, "request_id": request_id, "prompt": item["text"],
                           "options": options, "authorization": AUTHORIZATION,
                           "retry_of": retry_of, "retry_reason": retry_reason, "review_rejected": review_rejected}
                job = log.invoke("media_generation_service", "POST /v1/jobs", request,
                                 lambda request_id=request_id: client.generate(model, item["text"], options, request_id=request_id,
                                                                        authorization=AUTHORIZATION))
                deadline = time.time() + 300
                while (job.get("state") or job.get("status")) not in {"completed", "failed", "error", "unknown"}:
                    if time.time() > deadline:
                        raise RuntimeError(f"音频任务超时，保留原任务不自动重发：{job.get('id')}")
                    time.sleep(5)
                    job = log.invoke("media_generation_service", "GET /v1/jobs", {"job_id": job["id"]},
                                     lambda job=job: client.request("GET", f"/v1/jobs/{job['id']}"))
                state = job.get("state") or job.get("status")
                if state == "unknown" and not job.get("artifacts") and not retry_of:
                    job = log.invoke("media_generation_service", "GET /v1/jobs", {"job_id": job["id"]},
                                     lambda job=job: client.request("GET", f"/v1/jobs/{job['id']}"))
                    if (job.get("state") or job.get("status")) == "unknown" and not job.get("artifacts"):
                        retry_of = request_id
                        retry_reason = "follow-up 393：原任务查询仍unknown、无产物、无回执且不在运行"
                        continue
                if state != "completed":
                    raise RuntimeError(f"音频任务未完成，不自动重发：{job}")
                break
            files = log.invoke("media_generation_service", "GET artifacts",
                               {"job_id": job["id"], "output": str(manifest.parent)},
                               lambda job=job: client.download(job["id"], manifest.parent))
            audio = next((Path(value) for value in files if Path(value).suffix.lower() in {".mp3", ".wav", ".m4a"}), None)
            if audio is None:
                raise RuntimeError(f"音频任务没有可下载声音：{files}")
            target = manifest.parent / f"{item['id']}_s{attempt}{audio.suffix.lower()}"
            if audio != target:
                audio.replace(target)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(target), "-ar", "48000", "-ac", "1",
                            "-c:a", "pcm_s24le", str(wav)], check=True)
            record = {"request_id": request_id, "job_id": job["id"], "model": model,
                      "voice_id": options.get("voice_id"), "options": options, "text": item["text"], "attempt": attempt,
                      "retry_of": retry_of, "retry_reason": retry_reason,
                      "review_rejected": review_rejected,
                      "audio": wav.name, "sha256": hashlib.sha256(wav.read_bytes()).hexdigest()}
            records.put(wav.with_suffix(".json").name, record)
            print(item["id"], attempt, wav, flush=True)


def main() -> int:
    run_manifest(Path(sys.argv[1]).resolve(), sys.argv[2:])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
