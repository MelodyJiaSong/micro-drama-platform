# -*- coding: utf-8 -*-
"""技能卡的参考原件索引、时间轴审阅、用户反馈和已有回片查询。

索引只供本地检查。时间轴认可只记录内容审阅，不授权生成视频。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
from tools import shot_pack  # noqa: E402
from tools import shot_take  # noqa: E402
from tools import props_lib  # noqa: E402
from projects.ai_video_management.libs.common.asset_group import character_dirs  # noqa: E402

KIND = {".png": "image", ".jpg": "image", ".jpeg": "image", ".mp3": "audio", ".wav": "audio", ".mp4": "video"}
ROLE = {"image": "参考图", "audio": "声音参考", "video": "参考视频"}
STAGE_DIR = {"draft": "drafts", "final": "renders"}


def settings_dir(drama: str) -> Path:
    return REPO / "ai_videos" / drama / "2_世界观人设"


def skill_dirs(drama: str, keys: list[str]) -> list[Path]:
    out = []
    mds = [md for card in character_dirs(settings_dir(drama) / "characters") for md in card.glob("skills/k*/k*.md")]
    mds += (settings_dir(drama) / "classes").glob("*/skills/k*/k*.md")   # 按职业共用的技能（shengji_zhilu follow-up 108）
    for md in sorted(mds, key=lambda md: (md.parents[2].name, md.parent.name)):
        if md.stem == md.parent.name and (not keys or md.parent.name.split("_")[0] in keys):
            out.append(md.parent)
    return out


def shot(sd: Path) -> dict | None:
    """读技能卡的视频 prompt；没写就返回 None。"""
    text = (sd / (sd.name + ".md")).read_text(encoding="utf-8")
    if "## 技能视频 prompt" not in text:
        return None
    part = text[text.index("## 技能视频 prompt"):]
    m = re.search(r"^视频参考[:：]\s*(.+)$", part, re.M)
    b = re.search(r"```text\n(" + re.escape(sd.name) + r"_clip\n.*?)\n```", part, re.S)
    if not m or not b:
        raise SystemExit("%s：「技能视频 prompt」缺「视频参考:」行或 text 块" % sd.name)
    base = next(p for p in sd.parents if p.name == "2_世界观人设")
    refs = []
    for item in [x.strip() for x in m.group(1).split(";") if x.strip()]:
        key, rel = [x.strip().strip("`") for x in item.split("=", 1)]
        path = base / rel
        if not path.is_file():
            raise SystemExit("%s：参考文件不在 %s" % (sd.name, path))
        kind = KIND[path.suffix.lower()]
        refs.append({"key": key, "kind": kind, "role": ROLE[kind], "path": path.relative_to(REPO).as_posix()})
    body = b.group(1)
    owners = [sd.parents[1]]
    for ref in refs:
        path = REPO / ref["path"]
        owners.extend(p for p in path.parents if re.fullmatch(r"[cm]\d+_.+", p.name)
                      and (p / (p.name + ".md")).is_file())
    owners = list(dict.fromkeys(owners))
    added = []
    for owner in owners:
        for image in props_lib.character_props(owner):
            if any(r["path"] == image.relative_to(REPO).as_posix() for r in refs):
                continue
            refs.append({"key": image.stem, "kind": "image", "role": "固定武器", "path": image.relative_to(REPO).as_posix()})
            added.append(image.stem)
    if added:
        body, count = re.subn(r"^(参考[:：].*)$", lambda m: m.group(1) + "、" + "、".join(f"`{key}=>@`" for key in added), body, count=1, flags=re.M)
        if count != 1:
            raise ValueError(f"{sd.name} 缺参考行，不能挂固定武器")
    if any(props_lib.character_prop_keys(owner) for owner in owners):
        body += "\n固定武器：独立武器图锁形制、构件结构、材质与配色；持有数量按人物卡和本镜，同款单件母版可按规定持有多件。人物图、峰值图或运动参考中的武器不能覆盖独立图；动作中不得变形或增减。"
    return {"id": sd.name + "_clip", "text": body, "refs": refs}


TIME_LINE = re.compile(r"^(\d+(?:\.\d+)?(?:[–-]\d+(?:\.\d+)?)?秒)\s*(.+)$")
APPROVAL = re.compile(r"^时间轴审阅[:：].*指纹\s*`?([0-9a-f]{12})`?", re.M)


def timeline(s: dict) -> tuple[list[tuple[str, str]], str]:
    """(时间轴行, 指纹)。指纹只覆盖时长、位置行与分秒行：负面词、参考用法等改动不要求重审。"""
    rows, keep = [], []
    for ln in s["text"].splitlines():
        m = TIME_LINE.match(ln)
        if m:
            rows.append((m.group(1), m.group(2)))
        if m or ln.startswith(("时长：", "位置：")):
            keep.append(ln)
    return rows, hashlib.sha256("\n".join(keep).encode("utf-8")).hexdigest()[:12]


def timeline_table(sd: Path) -> str:
    s = shot(sd)
    if s is None:
        raise SystemExit("%s 还没有「技能视频 prompt」" % sd.name)
    rows, fp = timeline(s)
    if not rows:
        raise SystemExit("%s 的视频 prompt 没有「N–M秒 …」分秒行，写好时间轴再审" % sd.name)
    out = ["%s · %d 秒 · 时间轴指纹 `%s`" % (sd.name, duration(s), fp), "", "| 时间 | 画面 |", "|---|---|"]
    out += ["| %s | %s |" % (t, d.replace("|", "／")) for t, d in rows]
    return "\n".join(out)


def approved(sd: Path) -> str | None:
    text = (sd / (sd.name + ".md")).read_text(encoding="utf-8")
    m = APPROVAL.search(text[text.index("## 技能视频 prompt"):]) if "## 技能视频 prompt" in text else None
    return m.group(1) if m else None


def approve(sd: Path) -> str:
    """在卡的「技能视频 prompt」节记审阅行（替换旧记录）。只在用户于对话中认可时间轴表后运行。"""
    s = shot(sd)
    fp = timeline(s)[1]
    md = sd / (sd.name + ".md")
    text = md.read_text(encoding="utf-8")
    head, part = text[:text.index("## 技能视频 prompt")], text[text.index("## 技能视频 prompt"):]
    line = "时间轴审阅: 用户认可 %s · 指纹 `%s`" % (datetime.now().strftime("%Y-%m-%d %H:%M"), fp)
    part, n = APPROVAL.subn(line, part, count=1)
    if not n:
        part = re.sub(r"^(视频参考[:：])", lambda m: line + "\n\n" + m.group(1), part, count=1, flags=re.M)
    md.write_text(head + part, encoding="utf-8")
    return fp


def check_approved(sd: Path) -> None:
    fp = timeline(shot(sd))[1]
    if approved(sd) != fp:
        raise SystemExit("%s 的时间轴（指纹 %s）还没经用户审阅：先跑 python tools/skill_pack.py timeline，把表交给用户 review，"
                         "用户认可后用 approve 记录内容审阅。视频需要本批清单授权" % (sd.name, fp))


def sync(drama: str, keys: list[str]) -> int:
    bad = 0
    for sd in skill_dirs(drama, keys):
        try:
            s = shot(sd)
            if s is None:
                raise ValueError("缺技能视频 prompt")
            man = shot_pack.wanted(s)
            for ref in man["refs"]:
                ref.pop("file")
                ref["sha256"] = shot_pack.sha256(REPO / ref["src"])
        except (OSError, ValueError, SystemExit) as exc:
            print(f"  ! {sd.name} 原件索引未更新：{exc}")
            bad += 1
            continue
        pack = sd / shot_pack.PACK
        pack.mkdir(parents=True, exist_ok=True)
        prompt = shot_pack.filled(s["text"], s["refs"]) + "\n"
        (pack / "prompt.txt").write_text(prompt, encoding="utf-8", newline="\n")
        (pack / shot_pack.MANIFEST).write_text(json.dumps(man, ensure_ascii=False, indent=2) + "\n",
                                               encoding="utf-8", newline="\n")
        print(f"  ✓ {sd.name} 已核对 {len(man['refs'])} 个参考原件")
    return bad


def duration(s: dict) -> int:
    return next(int(ln[3:-1]) for ln in s["text"].splitlines() if ln.startswith("时长："))


def poll(drama: str, sd: Path, sid: str, interval: int = 20, tries: int = 90) -> int:
    pend = next((p for p in (sd / d / ".pending" / ("%s.json" % sid) for d in STAGE_DIR.values()) if p.is_file()), None)
    saved = json.loads(pend.read_text(encoding="utf-8")) if pend else {}
    stage = saved.get("stage", "draft")
    for _ in range(tries):
        d = shot_take.query(sd, sid, None)
        st = d.get("gen_status")
        print(time.strftime("%H:%M:%S"), sd.name, st, d.get("fail_reason", ""), flush=True)
        if st == "success":
            break
        if st in ("fail", "failed"):
            return 1
        time.sleep(interval)
    else:
        print("  · %s 还没出结果，之后用 poll 补收：%s" % (sd.name, sid))
        return 2
    want = None
    try:
        want = duration(shot(sd))
    except Exception:
        pass
    for attempt in range(1, shot_take.DOWNLOAD_RETRIES + 1):
        tmp = Path(tempfile.mkdtemp(prefix="dreamina_%s_" % sid[:8]))
        shot_take.query(sd, sid, tmp)
        vids = sorted(tmp.rglob("*.mp4"))
        if vids and not shot_take.media_problem(vids[0], want):
            break
        print("  · %s 下载不完整，重下 %d/%d" % (sd.name, attempt, shot_take.DOWNLOAD_RETRIES), flush=True)
    else:
        print("  ✗ %s 下载失败（已扣费，只重下不重提）：poll %s" % (sd.name, sid))
        return 1
    folder = sd / STAGE_DIR[stage] / ("%s_%s" % (datetime.now().strftime("%Y%m%d-%H%M%S"), sid[:8]))
    folder.mkdir(parents=True)
    shutil.copyfile(vids[0], folder / (sd.name + "_clip.mp4"))
    (folder / "prompt.txt").write_text(saved.get("prompt", ""), encoding="utf-8", newline="\n")
    (folder / "generation.json").write_text(json.dumps(
        {"key": sd.name + "_clip", "submit_id": sid, "stage": stage, "credits": saved.get("credits"),
         "downloaded_at": datetime.now().isoformat(timespec="seconds"), "video": sd.name + "_clip.mp4",
         "refs": [{k: r.get(k) for k in ("tag", "key", "src", "sha256")} for r in saved.get("manifest", {}).get("refs", [])]},
        ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if pend:
        pend.unlink()
    print("  ✓ %s → %s" % (sd.name, (folder / (sd.name + "_clip.mp4")).relative_to(REPO).as_posix()))
    next_steps(folder)
    return 0


FEEDBACK = "user_feedback.md"


def policy(sd: Path) -> dict:
    """剧级登记表里的 [policy]（没有登记表或没写就空）。"""
    import tomllib
    import qc
    drama = qc.drama_dir_of(sd)
    reg = drama / qc.DRAMA_REG if drama else None
    if not reg or not reg.is_file():
        return {}
    return tomllib.loads(reg.read_text(encoding="utf-8")).get("policy", {})


def latest_take(sd: Path) -> Path | None:
    takes = [d for sub in STAGE_DIR.values() for d in (sd / sub).glob("*/") if list(d.glob("*_clip.mp4"))]
    return max(takes, key=lambda d: d.name) if takes else None


def feedback_gate(sd: Path) -> str | None:
    """剧级策略要求时：上一条出片还没有用户反馈记录就不许再提交（dota_yingxiong follow-up 295）。返回拒绝理由或 None。"""
    if not policy(sd).get("wait_user_feedback_after_render"):
        return None
    take = latest_take(sd)
    if take and not (take / FEEDBACK).is_file():
        return ("%s 的上一条出片 %s 还没有用户反馈：先把片子发给用户，等用户回复后用 "
                "python tools/skill_pack.py feedback <剧> %s \"用户原话\" 记下，才能再提交（剧级策略 wait_user_feedback_after_render）"
                % (sd.name, take.relative_to(REPO).as_posix(), sd.name.split("_")[0]))
    return None


def feedback(sd: Path, text: str) -> Path:
    take = latest_take(sd)
    if not take:
        raise SystemExit("%s 还没有出片，不用记反馈" % sd.name)
    p = take / FEEDBACK
    old = p.read_text(encoding="utf-8") if p.is_file() else "# 用户反馈" + chr(10)
    line = "- %s：%s" % (datetime.now().strftime("%Y-%m-%d %H:%M"), text)
    p.write_text(old + chr(10) + line + chr(10), encoding="utf-8")
    return p


def next_steps(folder: Path) -> None:
    """片子落地后打印自检三步——只对有剧级登记表（已启用自检）的剧。"""
    import qc
    drama = qc.drama_dir_of(folder)
    if not drama or not (drama / qc.DRAMA_REG).exists():
        return
    rel = folder.relative_to(REPO).as_posix()
    print("  → 自检：")
    print("     python tools/motion_check.py %s/*_clip.mp4 --action <起势结束>-<收势开始> --sheet %s/sheet_4fps.jpg" % (rel, rel))
    print("     python tools/qc.py record %s --check video.slowmo=pass|fail --by machine --evidence \"…\"" % rel)
    print("     python tools/qc_review.py %s        # 当前运行时独立审稿" % rel)
    print("     python tools/qc.py gate %s          # 不过不交、不进成片" % rel)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="技能参考原件索引、审阅和回片查询")
    ap.add_argument("action", choices=("sync", "timeline", "approve", "poll", "feedback"))
    ap.add_argument("drama")
    ap.add_argument("rest", nargs="*")
    a = ap.parse_args()
    if a.action == "sync":
        return sync(a.drama, a.rest)
    if a.action == "poll":
        return poll(a.drama, skill_dirs(a.drama, a.rest[:1])[0], a.rest[1])
    if a.action == "feedback":
        if len(a.rest) < 2:
            raise SystemExit("用法：skill_pack.py feedback <剧> <技能键> \"用户原话\"")
        print("  ✓ 已记用户反馈 → %s" % feedback(skill_dirs(a.drama, a.rest[:1])[0], " ".join(a.rest[1:])).relative_to(REPO).as_posix())
        return 0
    dirs = skill_dirs(a.drama, a.rest)
    if a.action == "timeline":
        print("\n\n".join(timeline_table(sd) for sd in dirs))
        return 0
    if a.action == "approve":
        if not a.rest:
            raise SystemExit("approve 必须点名技能键（只记用户在对话里认可过的那几条）")
        for sd in dirs:
            print("  ✓ %s 时间轴审阅已记录，指纹 %s" % (sd.name, approve(sd)))
        return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
