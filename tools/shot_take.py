# -*- coding: utf-8 -*-
"""补收、登记与核对已生成的镜头。新生成由 tools/video_review.py 准备本批清单。"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
from tools import episode_shots  # noqa: E402

REVIEW_TEMPLATE = """# 审核：{key} · {take}

状态：待审核

Vision：

## 对的

-

## 不对的

-

## 结论

（保留 / 重出 / 改分镜后重出，写清原因）

## 怎么看的

（逐秒抽帧、全分辨率局部、与参考图并排、音量；判断「没有」之前先看全分辨率）
"""


def shot_folder(ep_dir: Path, key: str) -> Path:
    doc = episode_shots.scene_index(ep_dir)
    sid, _, st = key.rpartition("_")
    if sid not in doc.scenes or not any(sh.productionKey == key for sh in doc.scenes[sid].shots):
        raise ValueError(f"未登记的镜头 {key}")
    folder = ep_dir / "scenes" / sid / "shots" / st
    if not folder.resolve().is_relative_to(ep_dir.resolve()):
        raise ValueError("镜头目录超出本集")
    return folder


FILMING_MACHINE_CHECKS = ("filming.no_freeze", "filming.point_written", "filming.shot_junctions",
                          "filming.character_motive", "filming.reaction_restraint", "filming.cross_language",
                          "filming.no_cross_ref")
LINT_TAGS = {"[动机]": "filming.character_motive", "[过演]": "filming.reaction_restraint", "[跨语言]": "filming.cross_language", "[跨镜]": "filming.no_cross_ref"}


def filming_checks(ep_dir: Path, keys: list[str]) -> list[str]:
    """出片前的分镜机检（chuanyue_yiri follow-up 059）：剧级登记表（qc_checks.toml）里登记为闸门的分镜机检，
    提交前自动跑在要出的镜头上——没写看点、人物定格、镜间接点「重新开场」。没有登记表的剧不跑。"""
    import re
    if ep_dir.parent.name != "episodes":
        raise ValueError("只检查剧目录下的 episodes/<集>，请传入分集路径")
    drama = ep_dir.parent.parent
    if not (drama / "qc_checks.toml").is_file():
        return []
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import qc
    reg = qc.registry(drama)
    want = {c for c in FILMING_MACHINE_CHECKS if c in reg and reg[c].gate}
    targets = {m.groups() for k in keys if (m := re.fullmatch(r"(.+_s\d+)_(st\d+)", k))}
    probs: list[str] = []
    if not want:
        return []
    from tools.review_run import layout
    scenes = list(layout(ep_dir, sorted({sid for sid, _ in targets}))["scenes"].values())
    if want - {"filming.shot_junctions"}:
        from tools.filming_lint import lint_scenes
        for line in lint_scenes(scenes):
            sc, st = line.split(" ", 2)[:2]
            cid = next((c for t, c in LINT_TAGS.items() if t in line),
                       "filming.point_written" if "没写看点" in line else "filming.no_freeze")
            if (sc, st) in targets and cid in want:
                probs.append(cid + "：" + line)
    if "filming.shot_junctions" in want:
        from tools.shot_junctions import table
        head = None
        for row in table(scenes)[0]:
            if row.startswith("## "):
                head = re.findall(r"([A-Za-z0-9_-]+_s\d+)_(st\d+)", row)
            elif row.startswith("- ⚠") and head and set(head) & targets:
                probs.append("filming.shot_junctions：%s → %s %s" % ("_".join(head[0]), "_".join(head[1]), row[4:]))
    return probs


STAGES = ("draft", "final")
STAGE_DIR = {"draft": "drafts", "final": "renders"}     # 草稿单独一个目录（follow-up 266）
def make_take(ep_dir: Path, key: str, sid: str, video: Path, credits: int | None, model: str | None,
              sent: tuple[str, dict] | None = None, meta: dict | None = None) -> Path:
    """仅收已有回片。只记原请求快照，不从当前文件推测当时的提示词或参数。"""
    meta = meta or {}
    if meta.get("stage") not in STAGES:
        raise ValueError("缺原任务阶段，请按回执指定 draft 或 final")
    sd = shot_folder(ep_dir, key)
    manifest = sent[1] if sent else {}
    take = "%s_%s" % (datetime.now().strftime("%Y%m%d-%H%M%S"), sid[:8])
    folder = sd / STAGE_DIR[meta["stage"]] / take
    folder.mkdir(parents=True)
    dst = folder / (video.name if key in video.name else "%s_%s" % (key, video.name))
    shutil.copyfile(video, dst)
    record = {"key": key, "take": take, "submit_id": sid, "model": model or meta.get("model"),
              "stage": meta["stage"], "duration_s": meta.get("duration_s"), "ratio": meta.get("ratio"),
              "resolution": meta.get("resolution"), "credits": credits,
              "downloaded_at": datetime.now().isoformat(timespec="seconds"), "video": dst.name,
              "request_log": (ep_dir / "_internal" / "request_log.md").relative_to(REPO).as_posix(),
              "prompt_sha256": manifest.get("prompt_sha256"),
              "refs": [{k: r.get(k) for k in ("tag", "key", "kind", "role", "src", "sha256")} for r in manifest.get("refs", [])]}
    if meta.get("from_take"):
        record["from_take"] = meta["from_take"]
    (folder / "generation.json").write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    if sent is not None:
        (folder / "prompt.txt").write_text(sent[0], encoding="utf-8", newline="\n")
    (folder / "review.md").write_text(REVIEW_TEMPLATE.format(key=key, take=take), encoding="utf-8", newline="\n")
    return folder


def query(ep_dir: Path, sid: str, download_dir: Path | None) -> dict:
    cmd = [sys.executable, str(REPO / "tools" / "service_call.py"), "--target", ep_dir.relative_to(REPO).as_posix(), "--",
           "dreamina", "query_result", "--submit_id=%s" % sid]
    if download_dir is not None:
        download_dir.mkdir(parents=True, exist_ok=True)
        cmd.append("--download_dir=%s" % download_dir)
    r = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True, encoding="utf-8", errors="replace")
    try:
        return json.loads(r.stdout)
    except ValueError:
        return {"gen_status": "unparsed", "raw": (r.stdout + r.stderr)[-500:]}


DOWNLOAD_RETRIES = 3


def media_problem(video: Path, want_s: float | None = None) -> str:
    """'' when the file decodes end to end (and, if given, lasts about want_s); otherwise what is wrong.
    A download cut off mid-file still opens and reports a duration, so only a full decode catches it
    (2026-10-11: s2 st8 / st12 / st16 were truncated and recorded as takes)."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-f", "null", "-"], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    err = r.stderr.strip()
    if r.returncode != 0 or err:
        return "解码出错：" + (err.splitlines()[0][:160] if err else "ffmpeg rc=%d" % r.returncode)
    if want_s is not None:
        p = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
                           capture_output=True, text=True)
        try:
            dur = float(p.stdout.strip())
        except ValueError:
            return "读不出时长"
        if abs(dur - float(want_s)) > 0.5:
            return "时长 %.2f 秒，应为 %s 秒" % (dur, want_s)
    return ""


PENDING = ".pending"      # {drafts|renders}/.pending/{submit_id}.json：提交时的 prompt、manifest 与 meta，poll 补收时用


def pending_file(ep_dir: Path, key: str, sid: str, stage: str | None = None) -> Path:
    """给了 stage 就是那一步的目录；没给（poll 补收）就找已有的那一份，都没有按正式条目录。"""
    sd = shot_folder(ep_dir, key)
    paths = [sd / STAGE_DIR[s] / PENDING / ("%s.json" % sid) for s in ([stage] if stage else STAGES)]
    return next((p for p in paths if p.is_file()), paths[-1])


def wait_and_record(ep_dir: Path, key: str, sid: str, credits: int | None, model: str | None, interval: int, tries: int,
                    sent: tuple[str, dict] | None = None, meta: dict | None = None) -> int:
    pend = pending_file(ep_dir, key, sid)
    if sent is None and pend.is_file():
        saved = json.loads(pend.read_text(encoding="utf-8"))
        sent = (saved["prompt"], saved["manifest"])
        recorded = saved.get("meta") or {}
        if meta and recorded.get("stage") and meta["stage"] != recorded["stage"]:
            raise ValueError("指定阶段与原回执不符")
        meta = {**(meta or {}), **recorded}
    if (meta or {}).get("stage") not in STAGES:
        raise ValueError("原任务未记录阶段，请按回执指定 --stage")
    tmp = Path(tempfile.mkdtemp(prefix="dreamina_%s_" % sid[:8]))
    for _ in range(tries):
        d = query(ep_dir, sid, None)
        st = d.get("gen_status")
        print(time.strftime("%H:%M:%S"), key, st, (d.get("queue_info") or {}).get("queue_status", ""), d.get("fail_reason", ""), flush=True)
        if st == "success":
            videos: list[Path] = []
            want = next((float(ln[3:-1]) for ln in (sent[0] if sent else "").splitlines() if ln.startswith("时长：")), None)
            for attempt in range(1, DOWNLOAD_RETRIES + 1):  # 下载偶发超时（VPN 下 vlabvod），已扣费，只重下不重提
                query(ep_dir, sid, tmp)
                videos = sorted(p for p in tmp.rglob("*.mp4"))
                problems = [(v, media_problem(v, want)) for v in videos]
                if videos and not any(why for _, why in problems):
                    break
                for v, why in problems:          # 截断的文件删掉重下，不进条目录
                    if why:
                        print("  · %s 下载的文件不完整（%s），删掉重下" % (key, why), flush=True)
                        v.unlink(missing_ok=True)
                videos = []
                print("  · %s 下载失败，重试 %d/%d" % (key, attempt, DOWNLOAD_RETRIES), flush=True)
                time.sleep(10)
            if not videos:
                print("  ✗ 显示成功但没下载到视频：%s；稍后跑 poll %s（不会重复提交）" % (tmp, sid))
                return 1
            for v in videos:
                print("→ %s" % make_take(ep_dir, key, sid, v, credits, model, sent, meta=meta).relative_to(REPO).as_posix(), flush=True)
            shutil.rmtree(tmp, ignore_errors=True)
            pend.unlink(missing_ok=True)
            return 0
        if st in ("fail", "failed"):
            print(json.dumps(d, ensure_ascii=False)[:800])
            return 1
        time.sleep(interval)
    print("  ✗ %s 查询 %d 次仍未完成；稍后跑 poll %s（不会重复提交）" % (key, tries, sid))
    return 1


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="按原提交回执收取已有视频，不能提交新任务")
    ap.add_argument("action", choices=["poll", "record"])
    ap.add_argument("episode", type=Path)
    ap.add_argument("key", help="逐镜选包表的 productionKey")
    ap.add_argument("submit_id")
    ap.add_argument("--video", type=Path)
    ap.add_argument("--stage", choices=STAGES, help="原任务回执上的阶段")
    ap.add_argument("--credits", type=int)
    ap.add_argument("--model")
    ap.add_argument("--interval", type=int, default=60)
    ap.add_argument("--max", type=int, default=40, help="最多查询几次")
    a = ap.parse_args()
    ep_dir = a.episode.resolve()
    import re
    sid = a.submit_id
    if not re.fullmatch(r"[A-Za-z0-9_-]+", sid):
        ap.error("无效的原任务编号")
    sd = shot_folder(ep_dir, a.key)
    done = [t for s in STAGES for t in (sd / STAGE_DIR[s]).glob("*_%s" % sid[:8]) if t.is_dir()]
    if done:                               # 已收过（可能是别的会话收的）：再收一遍会多出一条重复、阶段还会记错
        print("  · %s 已收过：%s；不重复建条" % (sid, ", ".join(t.relative_to(REPO).as_posix() for t in done)))
        return 0
    meta = {"stage": a.stage} if a.stage else None
    if a.action == "record":
        if not a.stage or not a.video or not a.video.is_file():
            ap.error("请按原任务给出 --stage 和已下载的 --video 文件")
        folder = make_take(ep_dir, a.key, sid, a.video.resolve(), a.credits, a.model, meta=meta)
        print("→", folder.relative_to(REPO).as_posix())
        return 0
    return wait_and_record(ep_dir, a.key, sid, a.credits, a.model, a.interval, a.max, meta=meta)


if __name__ == "__main__":
    sys.exit(main())
