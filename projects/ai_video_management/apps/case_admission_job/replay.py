"""Explicit maintainer command for reviewed, trusted scripts. -I is not a security sandbox."""
import argparse
from importlib.metadata import version
import json
from pathlib import Path
import platform
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from libs.infrastructure.readers.case_admission__reader import (
    CaseAdmission, PACKS, binding, fingerprint, load_catalog, read_object, seal, unique_object, validate_fields,
    verify_pack, verify_replay,
)


def replay(folder: Path, row: dict, files: dict) -> dict:
    deps = (folder / "requirements.txt").read_text(encoding="utf8").splitlines()
    for line in deps:
        name, pin = line.split("==")
        if version(name) != pin:
            raise ValueError(f"依赖不匹配 {line}")
    observations = []
    for _ in range(2):
        with TemporaryDirectory() as tmp:
            if Path(tmp).resolve().is_relative_to(folder.resolve().parents[3]):
                raise ValueError("请将系统临时目录设在仓库外")
            with ZipFile(folder / "fixture.zip") as archive:
                for name, expected in files.items():
                    if name in ("case.zip", "fixture.zip", "guide.json"):
                        continue
                    if fingerprint(Path(archive.extract(name, tmp))) != expected:
                        raise ValueError(f"复跑材料变化 {name}")
            result = subprocess.run([sys.executable, "-I", "run.py"], cwd=tmp, capture_output=True,
                                    check=True, timeout=60, encoding="utf8")
            observations.append(json.loads(result.stdout, object_pairs_hook=unique_object))
    record = dict(seal=row["seal"], python=platform.python_version(), dependencies=deps,
                  observations=observations)
    verify_replay(row, record, folder)
    return record


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trusted", required=True, nargs="+", help="已人工核过脚本的包名，逐一列出")
    names = set(parser.parse_args().trusted)
    repo = Path(__file__).resolve().parents[4]
    registry = CaseAdmission(repo).registry
    workspace = read_object(registry.with_name("workspace.json"))
    graders = {g["id"]: g for g in workspace["graders"]}
    rows = {r["dataset"]: r for r in load_catalog(registry)["cases"] if r["grader"] == "paired"}
    if names - rows.keys():
        parser.error("仅支持登记过的成对用例")
    path = registry.with_name("replays.json")
    records = read_object(path) if path.exists() else {}
    for name in sorted(names):
        row = rows[name]
        validate_fields(row)
        dataset = next(d for d in workspace["datasets"] if d["id"] == name)
        case = next(c for c in dataset["cases"] if c["id"] == row["case"])
        folder = repo / PACKS / name
        files = verify_pack(folder, True)
        if seal(row, binding(dataset, case, graders), files) != row["seal"]:
            raise ValueError(f"{name} 复跑前须先核对定义与材料指纹")
        records[name] = replay(folder, row, files)
        print(name, "2/2")
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    temp.replace(path)


if __name__ == "__main__":
    main()
