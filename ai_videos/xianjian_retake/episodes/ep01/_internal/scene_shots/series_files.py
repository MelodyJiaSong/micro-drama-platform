from __future__ import annotations

import hashlib
import json
import re
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.relative_to(Path.cwd())
E = ROOT.parent.parent
D = E.parent.parent
I = E / "_internal/island_v4"
P = E / "previews"
CACHE = Path(".audit/scene_shots/series")
CACHE.mkdir(parents=True, exist_ok=True)
FILMS = (
    "ep02_crossing",
    "ep03_landfall",
    "ep03_grove_final111",
    "ep03_lotus_take133",
    "ep03_grove_screen",
    "ep03_grove_guard_cut",
)


def read(p):
    return json.loads(Path(p).read_text(encoding="utf-8-sig"))


def sha(p):
    with Path(p).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def write(p, data):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    content = (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode()
    if p.exists() and p.read_bytes() == content:
        return
    tmp = p.with_suffix(p.suffix + ".part")
    tmp.write_bytes(content)
    tmp.replace(p)


@lru_cache(maxsize=1)
def service_receipts():
    """Index final service responses. A quote on a failed/pending job is not a debit."""
    success = {}
    failed = set()
    with (E / "_internal/request_log.md").open(encoding="utf-8-sig") as log:
        heading = ""
        for line in log:
            if line.startswith("## "):
                heading = line
                continue
            if (
                "query_result" not in heading
                or "credit_count" not in line
                or not line.lstrip().startswith('"stdout":')
            ):
                continue
            try:
                response = json.loads(
                    json.loads(line.split(":", 1)[1].rstrip().rstrip(","))
                )
            except (json.JSONDecodeError, TypeError):
                continue
            if not isinstance(response, dict) or not (sid := response.get("submit_id")):
                continue
            if response.get("gen_status") == "fail":
                failed.add(sid)
            elif response.get("gen_status") == "success":
                amount = response["credit_count"]
                if (
                    type(amount) is not int
                    or amount < 0
                    or success.setdefault(sid, amount) != amount
                ):
                    raise ValueError(f"回执积分冲突 {sid}")
    if set(success) & failed:
        raise ValueError("同一提交的终态冲突，需要核对回执")
    return success, failed


def verified_credits(submit, amount):
    success, _ = service_receipts()
    if type(amount) is not int or success.get(submit) != amount:
        raise ValueError(f"积分与成功回执未对齐 {submit}")
    return amount


@lru_cache(maxsize=1)
def submission_times():
    """Time of the confirmed submission. Never use filesystem or retrieval order."""
    stamps = {}
    token = re.compile(r'"submit_id"\s*:\s*"([0-9a-f-]{36})"')
    with (E / "_internal/request_log.md").open(encoding="utf-8-sig") as log:
        heading = ""
        for line in log:
            if line.startswith("## "):
                heading = line
                continue
            if "submit_id" not in line:
                continue
            if "reviewed_submission" in heading and (m := token.search(line)):
                stamps.setdefault(m[1], heading.split()[1])
            elif "multimodal2video" in heading and line.lstrip().startswith(
                '"stdout":'
            ):
                try:
                    result = json.loads(
                        json.loads(line.split(":", 1)[1].rstrip().rstrip(","))
                    )
                except (json.JSONDecodeError, TypeError):
                    continue
                if (
                    isinstance(result, dict)
                    and result.get("submit_id")
                    and result.get("prompt")
                ):
                    stamps.setdefault(result["submit_id"], heading.split()[1])
    # Earlier signed receipts saved the start of the submission alongside the result.
    for f in I.glob("**/video.json"):
        sent = f.with_name("sent.json")
        receipt = f.with_name("receipt.json")
        r = read(f)
        sid = r.get("sid", r.get("id"))
        if sid not in stamps:
            when = (read(sent).get("time") if sent.exists() else None) or (
                read(receipt).get("at") if receipt.exists() else None
            )
            if when:
                stamps[sid] = when
    # These four requests had no synchronous receipt. The original batch ledger
    # records the submission time, preceding recovery through a later task list.
    for f in (E / "_internal/s1_summit/sluice/ledger").glob("*.json"):
        r = read(f)
        if r.get("sid") and r.get("time"):
            stamps.setdefault(r["sid"], r["time"])
    return stamps


def sources():
    # EP01 has its own frame-exact review ledger. Only scan the original receipts,
    # skipping duplicate copies in staging, old QC packages, and rendered excerpts.
    seen = set()
    for f in sorted((E / "scenes").glob("s*/**/renders/*/generation.json")):
        v = read(f)
        if int(v["key"].split("_")[1][1:]) < 7:
            continue
        sid = v["submit_id"]
        assert sid not in seen, f
        seen.add(sid)
        yield f, v, sid, f.parent / v["video"]
    for f in sorted(I.glob("**/video.json")):
        if f.relative_to(I).parts[0].startswith(("hall", "inn")):
            continue
        v = read(f)
        sid = v.get("sid", v.get("id"))
        assert sid and sid not in seen, f
        seen.add(sid)
        yield f, v, sid, Path(v.get("file") or f.with_name("original.mp4"))
