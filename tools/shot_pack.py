# -*- coding: utf-8 -*-
"""短剧逐镜输入核对。check 只读，sync 只更新指定集的审核报告。

    python tools/shot_pack.py check <集目录> [分集_场_镜]
    python tools/shot_pack.py sync <集目录> [分集_场_镜]

写报告时始终以整集为单位重算。镜头键用于定位所关心的行。
不复制上传件、不改写选包、原件或审批。独立技能的本地清单不作为剧集输入。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
PACK = "资料包"
MANIFEST = "manifest.json"
KIND_ZH = {"image": "图片", "video": "视频", "audio": "音频"}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def previz_problems(sd: Path) -> list[str]:
    """走位预演视频是不是按当前 overhead 渲染的：配置要等于 overhead 现在生成的，渲染戳要等于配置现在的输入
    （EP1 s4 曾经 overhead 改了、previz 没重渲，资料包照旧送出旧走位，follow-up 279）。"""
    from tools import overhead_previz
    from tools.previz.planschema import PREVIZ_STAMP, render_inputs
    cfg = sd / "previz" / "previz_config.toml"
    stamp = sd / "previz" / (sd.name + PREVIZ_STAMP)
    redo = "重跑 python tools/overhead_previz.py %s --render 后再 sync" % sd.relative_to(REPO).as_posix()
    try:
        current = overhead_previz.config(sd)
    except Exception as exc:          # overhead 本身读不出：交给 overhead 那一项去报
        return ["按 overhead 生成 previz 配置失败（%s）：%s" % (exc, redo)]
    if not cfg.is_file() or cfg.read_text(encoding="utf-8") != current:
        return ["previz_config.toml 不是按当前 overhead 生成的：" + redo]
    if not stamp.is_file() or json.loads(stamp.read_text(encoding="utf-8")) != render_inputs(cfg):
        return ["走位预演视频不是按当前 previz 配置渲染的：" + redo]
    return []


def upload_tags(refs: list[dict]) -> list[str]:
    """上传顺序编号：同类文件各自从 1 编号（@图片1、@图片2、@音频1 …）。"""
    seen: dict[str, int] = {}
    out = []
    for r in refs:
        seen[r["kind"]] = seen.get(r["kind"], 0) + 1
        out.append("@%s%d" % (KIND_ZH[r["kind"]], seen[r["kind"]]))
    return out


def pack_name(i: int, tag: str, ref: dict) -> str:
    return "%02d_%s_%s%s" % (i, tag.lstrip("@"), ref["key"], Path(ref["path"]).suffix)


def filled(text: str, refs: list[dict]) -> str:
    """把「参考：」行里的 `key=>@` 占位填成上传编号 `key=>@图片N`；正文仍按 key 指认参考。"""
    out = []
    for line in text.split("\n"):
        if line.startswith("参考："):
            for r, tag in zip(refs, upload_tags(refs)):
                line = line.replace("`%s=>@`" % r["key"], "`%s=>%s`" % (r["key"], tag), 1)
        out.append(line)
    return "\n".join(out)


def wanted(shot: dict) -> dict:
    refs = shot.get("refs", [])
    return {"key": shot["id"], "prompt_sha256": hashlib.sha256(shot["text"].encode("utf-8")).hexdigest(),
            "refs": [{"tag": tag, "key": r["key"], "kind": r["kind"], "role": r["role"], "src": r["path"], "file": pack_name(i, tag, r)}
                     for i, (r, tag) in enumerate(zip(refs, upload_tags(refs)), 1)]}


def scene_input_packs(episode: Path, sync: bool, key: str | None = None) -> int:
    """核验主版逐镜指针。同步只刷新报告，不改写已绑定的原件、审批或旧资料包。"""
    from tools.seedance_audit import audit_episode
    from tempfile import NamedTemporaryFile

    report = audit_episode(episode)
    if key:
        scene, _, number = key.rpartition("_")
        selection = report["scenes"].get(scene, {}).get("shots", {}).get(number)
        if not selection:
            raise ValueError(f"镜头未登记，须用选包表的 productionKey（如 ep01_s1_st1）：{key}")
    if sync:
        dest = episode / "_internal/seedance_audit.json"
        with NamedTemporaryFile(dir=dest.parent, delete=False, encoding="utf8", mode="w") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
            f.write("\n")
        Path(f.name).replace(dest)
    counts = report["totals"]
    print(f"逐场输入通过 {counts['passedScenes']}/{counts['scenes']} 场，"
          f"{counts['passedShots']}/{counts['shots']} 镜")
    if key:
        problems = [c["reason"] for c in selection if c.get("status") != "passed"]
        print(key, "；".join(dict.fromkeys(problems)) or "通过")
        return int(bool(problems))
    for scene, row in report["scenes"].items():
        if not row["passed"]:
            print(scene, "；".join(dict.fromkeys(c["reason"] for c in row["checks"] if c.get("reason"))))
    return int(not counts["scenes"] or counts["scenes"] != counts["passedScenes"]
               or counts["shots"] != counts["passedShots"])


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="核验剧级登记、逐场选包与实际 Seedance 输入")
    ap.add_argument("action", choices=["sync", "check"])
    ap.add_argument("episode", type=Path)
    ap.add_argument("key", nargs="?", help="选包表的 productionKey，例如 ep01_s1_st1")
    a = ap.parse_args()
    try:
        return scene_input_packs(a.episode.resolve(), a.action == "sync", a.key)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print("逐镜输入核验失败。", str(exc).splitlines()[0])
        return 1


if __name__ == "__main__":
    sys.exit(main())
