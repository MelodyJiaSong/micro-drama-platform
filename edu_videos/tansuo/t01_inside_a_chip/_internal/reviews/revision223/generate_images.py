import hashlib
import json
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
TOPIC = ROOT / "edu_videos/tansuo/t01_inside_a_chip"
MANIFEST = TOPIC / "storyboard/image_prompts/v7/manifest.json"
LOGS = TOPIC / "_internal/reviews/revision223/logs"
LOGS.mkdir(parents=True, exist_ok=True)
lock = threading.Lock()


def save(data):
    temporary = MANIFEST.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(MANIFEST)


def generate(entry):
    shot = entry["shot"]
    target = ROOT / entry["output"]
    command = [sys.executable, str(ROOT / "tools/codex_image.py"), "--out", entry["output"],
               "--prompt-file", entry["prompt"], "--timeout", "900"]
    for reference in entry["reference_images"] + [f"edu_videos/tansuo/t01_inside_a_chip/storyboard/frames/{anchor}.png"
                                                  for anchor in entry.get("continuity_anchors", [])]:
        if not (ROOT / reference).is_file():
            raise RuntimeError(f"{shot} 缺少连续性参考图：{reference}")
        command += ["--ref", reference]
    started = datetime.now(timezone.utc).isoformat()
    with (LOGS / f"{shot}.log").open("w", encoding="utf-8") as output:
        completed = subprocess.run(command, cwd=ROOT, stdout=output, stderr=subprocess.STDOUT, timeout=1000)
    status = "generated" if completed.returncode == 0 and target.is_file() else "failed"
    with lock:
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        current = next(item for item in data["entries"] if item["shot"] == shot)
        current.update({"status": status, "returncode": completed.returncode,
                        "started_utc": started, "finished_utc": datetime.now(timezone.utc).isoformat(),
                        "log": (LOGS / f"{shot}.log").relative_to(ROOT).as_posix()})
        if target.is_file():
            current["sha256"] = hashlib.sha256(target.read_bytes()).hexdigest()
            current["bytes"] = target.stat().st_size
        save(data)
    return shot, status, completed.returncode


data = json.loads(MANIFEST.read_text(encoding="utf-8"))
selected = set(sys.argv[1:])
entries = [entry for entry in data["entries"]
           if ((entry["status"] == "pending" and not entry.get("anchor_generation"))
               or entry["status"] == "retry_allowed_no_artifact")
           and (not selected or entry["shot"] in selected)]
entries.sort(key=lambda entry: not entry.get("anchor_generation", False))
if not entries:
    raise SystemExit("没有可生成的非关键镜；失败任务须先查日志，不能自动重提")
print(f"生成{len(entries)}张，最多2路并发；失败不自动重提", flush=True)
failures = []
with ThreadPoolExecutor(max_workers=2) as pool:
    futures = {pool.submit(generate, entry): entry["shot"] for entry in entries}
    for future in as_completed(futures):
        shot = futures[future]
        try:
            result = future.result()
            print(result, flush=True)
            if result[1] != "generated":
                failures.append(result)
        except Exception as error:
            print((shot, "failed", str(error)), flush=True)
            failures.append((shot, str(error)))
print(json.dumps({"requested": len(entries), "failures": failures}, ensure_ascii=False, indent=2), flush=True)
if failures:
    raise SystemExit(1)
