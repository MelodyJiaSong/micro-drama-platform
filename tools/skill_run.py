# -*- coding: utf-8 -*-
"""技能卡的前期准备和已经回片的自检。

默认执行前期检查。--until post 仅核对匹配当前内容与参考的已有回片。
用户单项放行通过 qc.py override 记录。生成视频必须另走本批清单。
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import re
import subprocess
import sys
import threading
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tools"))
from tools import skill_pack  # noqa: E402
import qc  # noqa: E402
import qc_pre  # noqa: E402

PY = sys.executable
IMG_LOCK = threading.Lock()
LOG_LOCK = threading.Lock()
UNVERIFIABLE = {"keyframe.scale"}                      # 画面无法换算真实尺寸：改图也难解决，要用户定
STATE = "run_state.json"
WHEN_WORDS = ("眩晕", "减速", "一镜到底")


class Stop(Exception):
    """这条技能要停下：need = user（用户判断）/ agent（代理改规格、改图后再跑）/ error。"""

    def __init__(self, need: str, msg: str):
        super().__init__(msg)
        self.need = need


def audit_dir() -> Path:
    d = REPO / ".audit" / "adhoc_agents" / datetime.now().strftime("%Y-%m-%d") / "skill_run"
    d.mkdir(parents=True, exist_ok=True)
    return d


def log(sd: Path, msg: str) -> None:
    line = "%s %s %s" % (datetime.now().strftime("%H:%M:%S"), sd.name, msg)
    with LOG_LOCK:
        print(line, flush=True)
        with (audit_dir() / "run.log").open("a", encoding="utf-8") as fh:
            fh.write(line + "\n")


def save_state(sd: Path, step: str, status: str, detail: str = "") -> None:
    (sd / STATE).write_text(json.dumps({"step": step, "status": status, "detail": detail,
                                        "updated": datetime.now().isoformat(timespec="seconds")},
                                       ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def run(sd: Path, args: list[str], name: str, timeout: int = 7200) -> subprocess.CompletedProcess:
    r = subprocess.run([PY, *args], cwd=REPO, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       timeout=timeout)
    with (audit_dir() / ("%s_%s.log" % (sd.name, name))).open("a", encoding="utf-8") as fh:
        fh.write("$ %s\n%s\n%s\n[exit %s]\n" % (" ".join(args), r.stdout, r.stderr, r.returncode))
    return r


def keyframes(drama: str, sd: Path) -> None:
    text = (sd / (sd.name + ".md")).read_text(encoding="utf-8")
    part = text[text.index("## 技能视频 prompt"):] if "## 技能视频 prompt" in text else ""
    m = re.search(r"^视频参考[:：]\s*(.+)$", part, re.M)
    if not m:                                              # skill_pack.shot 遇到缺图会直接退出，这里自己读参考行
        raise Stop("agent", "技能卡还没有「技能视频 prompt」或「视频参考:」行")
    base = skill_pack.settings_dir(drama)
    for item in [x.strip() for x in m.group(1).split(";") if x.strip()]:
        key, rel = [x.strip().strip("`") for x in item.split("=", 1)]
        if not re.search(r"_(start|peak)$", key):
            continue
        img = base / rel
        if img.exists():
            continue
        prompt, refs = img.with_suffix(".txt"), img.with_suffix(".refs")
        if not (prompt.exists() and refs.exists()):
            raise Stop("agent", "缺关键帧 %s，且没有 %s / %s 可以自动出图" % (img.name, prompt.name, refs.name))
        ref_args = [x for line in refs.read_text(encoding="utf-8").splitlines() if line.strip()
                    for x in ("--ref", line.strip())]
        with IMG_LOCK:
            log(sd, "出关键帧 %s" % img.name)
            r = run(sd, ["tools/codex_image.py", "--out", str(img), "--prompt-file", str(prompt), *ref_args],
                    "keyframe", timeout=1800)
        if r.returncode != 0 or not img.exists():
            raise Stop("error", "关键帧 %s 未确认成功，先查询原请求：%s" % (img.name, audit_dir()))
        log(sd, "关键帧 %s 已生成，待看图" % img.name)


def pre(sd: Path) -> None:
    p = sd / qc_pre.RESULT
    data0 = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    reg = qc.registry(qc.drama_dir_of(sd))
    wanted = [c.id for c in reg.values() if c.stage in qc_pre.PRE_STAGES and c.kind == "review"]
    reviewed = all(cid in data0.get("checks", {}) for cid in wanted)
    fresh = data0.get("sha256") == qc_pre.digest(sd) and reviewed   # 审稿上次崩了也要重跑（follow-up 296）
    if not fresh:
        log(sd, "出片前机检 + 多视角审稿")
        run(sd, ["tools/qc_pre.py", "machine", str(sd)], "pre_machine")
        run(sd, ["tools/qc_review.py", str(sd), "--pre"], "pre_review")
    block, soft = qc_pre.gate(sd)
    if not block:
        log(sd, "出片前闸门通过" + ("（放行 / 软提示 %d 项）" % len(soft) if soft else ""))
        return
    data = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {"checks": {}}
    fails = {k: v for k, v in data.get("checks", {}).items() if v.get("verdict") == "fail"}
    if not fails:
        raise Stop("agent", "；".join(block))
    unver = [k for k in fails if k in UNVERIFIABLE]
    fixable = [k for k in fails if k not in UNVERIFIABLE]
    lines = ["出片前闸门不通过"]
    if fixable:
        lines.append("改规格 / 改图能解决：" + "；".join("%s — %s" % (k, fails[k].get("evidence", "")[:160]) for k in fixable))
    if unver:
        lines.append("画面无法验证类（请用户当场决定放行或重画）：" + "、".join(unver))
    raise Stop("agent" if fixable else "user", "\n".join(lines))


def current_render(sd: Path) -> Path | None:
    pack = sd / qc_pre.PACK / "prompt.txt"
    want = pack.read_text(encoding="utf-8").strip() if pack.exists() else None
    refs = qc_pre.manifest(sd).get("refs", [])
    expected = [(r["key"], r["sha256"]) for r in refs]
    for rd in sorted((sd / "renders").glob("*/"), reverse=True):
        got = rd / "prompt.txt"
        record = rd / "generation.json"
        if not (want and got.is_file() and record.is_file() and list(rd.glob("*_clip.mp4"))):
            continue
        if got.read_text(encoding="utf-8").strip() != want:
            continue
        saved = json.loads(record.read_text(encoding="utf-8")).get("refs", [])
        if [(r.get("key"), r.get("sha256")) for r in saved] == expected:
            return rd
    return None


def action_window(sd: Path) -> str:
    beats = skill_pack.timeline(skill_pack.shot(sd))[0]
    start = end = None
    for t, text in beats:
        m = re.match(r"([\d.]+)[–-]([\d.]+)", t)
        if not m:
            continue
        if "起势" in text[:6]:
            start = m.group(2)
        if "收势" in text[:6]:
            end = m.group(1)
    return "%s-%s" % (start or "1.0", end or str(max(skill_pack.duration(skill_pack.shot(sd)) - 2, 2)))


def whens(sd: Path) -> list[str]:
    text = (sd / (sd.name + ".md")).read_text(encoding="utf-8")
    body = text[text.index("## 技能视频 prompt"):] if "## 技能视频 prompt" in text else text
    body = "\n".join(ln for ln in body.splitlines() if not ln.startswith("负面词"))
    found = [w for w in WHEN_WORDS if w in body]
    if "一镜到底" in qc.forced_when(sd) and "一镜到底" not in found:
        found.append("一镜到底")
    return found


def post(sd: Path, rd: Path) -> None:
    data = qc.load_qc(rd)
    clip = next(rd.glob("*_clip.mp4"))
    if "video.slowmo" not in data.get("checks", {}):
        win = action_window(sd)
        r = run(sd, ["tools/motion_check.py", str(clip), "--action", win, "--sheet", str(rd / "sheet_4fps.jpg")], "motion")
        bad = any(k in r.stdout for k in ("慢动作嫌疑", "定格")) and "未见慢动作嫌疑" not in r.stdout
        ev = "motion_check 动作段 %s s：%s（拼图 sheet_4fps.jpg 待代理看过写 review.md）" % (
            win, (r.stdout.strip().splitlines() or ["无输出"])[-1][:200])
        run(sd, ["tools/qc.py", "record", str(rd), "--check", "video.slowmo=%s" % ("fail" if bad else "pass"),
                 "--by", "machine", "--evidence", ev], "record")
        log(sd, "流畅机检 %s（%s）" % ("可疑" if bad else "通过", win))
        if "一镜到底" in whens(sd):                           # 剪切检测同一次 motion_check 输出（follow-up 295）
            cut = next((ln.strip() for ln in r.stdout.splitlines() if "剪切" in ln), "")
            fail = "疑似剪切" in cut
            run(sd, ["tools/qc.py", "record", str(rd), "--check", "video.onetake_cuts=%s" % ("fail" if fail else "pass"),
                     "--by", "machine", "--evidence", "motion_check 剪切检测：%s" % (cut or "无输出")], "record")
            log(sd, "一镜到底机检 %s" % ("有剪切" if fail else "通过"))
    wh = whens(sd)
    reviewed = any(v.get("by") == "review" for v in qc.load_qc(rd).get("checks", {}).values())
    if not reviewed:
        log(sd, "出片后多视角审稿" + ("（%s）" % "、".join(wh) if wh else ""))
        run(sd, ["tools/qc_review.py", str(rd), *[x for w in wh for x in ("--when", w)]], "post_review")
    r = run(sd, ["tools/qc.py", "gate", str(rd), *[x for w in wh for x in ("--when", w)]], "post_gate")
    if r.returncode != 0:
        raise Stop("agent", "出片后闸门不通过：%s\n%s" % (rd.relative_to(REPO).as_posix(), (r.stderr or r.stdout)[-800:]))
    log(sd, "出片后闸门通过：%s" % rd.relative_to(REPO).as_posix())


# ── 编排 ─────────────────────────────────────────────────

def one(drama: str, sd: Path, a: argparse.Namespace) -> tuple[str, str, str]:
    step = "sync"
    try:
        if a.until == "pre":
            step = "keyframe"
            save_state(sd, step, "running")
            keyframes(drama, sd)
            step = "sync"
        save_state(sd, step, "running")
        if skill_pack.sync(drama, [sd.name.split("_")[0]]):
            raise Stop("agent", "参考原件缺失或索引失败")
        if a.until == "pre":
            step = "pre"
            save_state(sd, step, "running")
            pre(sd)
            save_state(sd, step, "done", "前期检查通过，视频需另走本批清单")
            return sd.name, "done", "前期检查通过"
        step = "post"
        rd = current_render(sd)
        if not rd:
            raise Stop("agent", "没有与本次内容和原件匹配的回片")
        save_state(sd, step, "running", rd.relative_to(REPO).as_posix())
        post(sd, rd)
        save_state(sd, "post", "passed", rd.relative_to(REPO).as_posix())
        return sd.name, "passed", "出片后闸门通过：%s（拼图待代理看过写 review.md）" % rd.relative_to(REPO).as_posix()
    except Stop as e:
        save_state(sd, step, "needs_" + e.need, str(e))
        log(sd, "停在 %s（需要 %s）：%s" % (step, e.need, str(e).splitlines()[0]))
        return sd.name, "needs_" + e.need, str(e)
    except Exception as e:                                   # 工具异常：记下来，别的技能继续
        save_state(sd, step, "error", repr(e))
        log(sd, "异常 %s：%r" % (step, e))
        return sd.name, "error", repr(e)


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("drama")
    ap.add_argument("keys", nargs="+")
    ap.add_argument("--until", choices=("pre", "post"), default="pre")
    ap.add_argument("--status", action="store_true", help="只打印每条停在哪一步")
    a = ap.parse_args(argv)
    dirs = skill_pack.skill_dirs(a.drama, a.keys)
    if not dirs:
        raise SystemExit("找不到技能：%s" % " ".join(a.keys))
    if a.status:
        for sd in dirs:
            st = json.loads((sd / STATE).read_text(encoding="utf-8")) if (sd / STATE).exists() else {}
            print("%-26s %-8s %-14s %s  %s" % (sd.name, st.get("step", "-"), st.get("status", "未跑"),
                                               st.get("updated", ""), st.get("detail", "")[:200]))
        return 0
    with cf.ThreadPoolExecutor(max_workers=len(dirs)) as ex:
        results = list(ex.map(lambda sd: one(a.drama, sd, a), dirs))
    print("\n== 汇总 ==")
    for name, status, detail in results:
        print("%-26s %-12s %s" % (name, status, detail))
    return 0 if all(s in ("passed", "done") for _, s, _ in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
