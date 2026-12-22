import argparse
import json
from pathlib import Path
import subprocess
import time


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("queue")
    parser.add_argument("--engine", default="C:/workspace/toyxyz_RGBMocap")
    args = parser.parse_args()
    queue_path = Path(args.queue).resolve()
    queue = json.loads(queue_path.read_text(encoding="utf-8"))
    engine = Path(args.engine).resolve()
    log_dir = queue_path.parent.parent / "logs" / "previews"
    log_dir.mkdir(parents=True, exist_ok=True)
    records = []
    for index, job in enumerate(queue["jobs"], 1):
        output = Path(job[job.index("--output") + 1])
        clip_id = output.parent.name
        if output.is_file():
            records.append({"clip_id": clip_id, "status": "skipped_existing", "output": str(output)})
            continue
        command = ["cmd.exe", "/c", str(engine / "RGBMoCapCLI.cmd"), *job, "--json"]
        started = time.perf_counter()
        result = subprocess.run(command, cwd=engine, capture_output=True)
        elapsed = time.perf_counter() - started
        log_dir.joinpath(f"{clip_id}.log").write_bytes(result.stdout + result.stderr)
        records.append({"clip_id": clip_id, "status": "pass" if result.returncode == 0 and output.is_file() else "fail", "returncode": result.returncode, "seconds": elapsed, "output": str(output)})
        queue_path.with_suffix(".receipts.json").write_text(json.dumps({"records": records}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": all(item["status"] != "fail" for item in records), "records": records}, ensure_ascii=False))
    raise SystemExit(0 if all(item["status"] != "fail" for item in records) else 1)


if __name__ == "__main__":
    main()
