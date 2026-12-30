import concurrent.futures
import hashlib
import json
import subprocess
import sys
from pathlib import Path

SB = Path(__file__).resolve().parent
TOPIC = SB.parent
ROOT = TOPIC.parents[3]
MANIFEST = SB / "image_prompts/v7/manifest_layers250.json"
LOG_DIR = TOPIC / "_internal/reviews/revision250/image_generation"
REFS = [
    ROOT / "ai_videos/edu_videos/tansuo/_shared/cast/lin/turnaround.png",
    ROOT / "ai_videos/edu_videos/tansuo/_shared/cast/kai/turnaround.png",
]


def generate(entry):
    out = ROOT / entry["output"]
    prompt = ROOT / entry["prompt"]
    log = LOG_DIR / f"{entry['shot']}.log"
    if out.is_file():
        return entry["shot"], 0, "already_exists"
    references = list(REFS)
    if entry["shot"] in {"v7_19", "v7_20", "v7_26", "v7_27", "v7_30"}:
        references.insert(0, SB / "frames/v7_18_regions250.png")
    if entry["shot"] == "v7_32":
        references.insert(0, SB / "frames/v7_30_team250_v2.png")
    if entry["shot"] == "v7_35":
        references.insert(0, SB / "frames/v7_16_stack250.png")
    command = [
        sys.executable, str(ROOT / "tools/codex_image.py"),
        "--out", str(out), "--prompt-file", str(prompt),
    ]
    for reference in references:
        command.extend(["--ref", str(reference)])
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900)
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text(result.stdout + "\n" + result.stderr, encoding="utf-8")
    return entry["shot"], result.returncode, f"{entry['shot']}: returncode={result.returncode}, log={log}"


def main():
    data = json.loads(MANIFEST.read_text(encoding="utf-8-sig"))
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    results = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        futures = {pool.submit(generate, entry): entry for entry in data["entries"]}
        for future in concurrent.futures.as_completed(futures):
            shot, code, message = future.result()
            results[shot] = code
            print(message, flush=True)
    for entry in data["entries"]:
        out = ROOT / entry["output"]
        code = results[entry["shot"]]
        entry["status"] = "generated_pending_visual_review" if code == 0 and out.is_file() else "generation_failed"
        if out.is_file():
            entry["sha256"] = hashlib.sha256(out.read_bytes()).hexdigest()
            entry["bytes"] = out.stat().st_size
    data["generation_completed"] = all(code == 0 for code in results.values())
    MANIFEST.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"generated": sum(code == 0 for code in results.values()), "total": len(results)}, ensure_ascii=False))
    if not data["generation_completed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
