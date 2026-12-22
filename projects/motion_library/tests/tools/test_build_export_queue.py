import json
from pathlib import Path
import subprocess
import sys


def test_pair_exports_only_reviewed_people(tmp_path):
    root = tmp_path / "library"
    catalog = root / "catalog"
    catalog.mkdir(parents=True)
    queue = catalog / "reconstruction.json"
    queue.write_text(json.dumps({"jobs": [[
        "reconstruct", str(root / "clips/clip_0001/clip.mp4"), "--project", str(root / "workspaces/clip_0001"),
        "--find-person", "--person", "1", "--person", "4",
    ]]}), encoding="utf-8")
    output = catalog / "export.json"
    script = Path(__file__).resolve().parents[2] / "tools/build_export_queue.py"

    subprocess.run([sys.executable, str(script), str(queue), str(output)], check=True, capture_output=True)

    jobs = json.loads(output.read_text(encoding="utf-8"))["jobs"]
    assert jobs
    for job in jobs:
        assert "--all-takes" not in job
        selected = [job[index + 1] for index, value in enumerate(job) if value == "--person"]
        assert selected == ["1", "4"]
