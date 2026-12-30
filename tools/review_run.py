# -*- coding: utf-8 -*-
"""独立审查。每项仅一位与主会话同运行时的审稿人，保留作者隔离与本人打勾。

    python tools/review_run.py new <集目录> --stage pregen|take|cut|episode
    python tools/review_run.py dispatch <审查单> <代号> --runner auto --model auto --prompt-file <指令>
    python tools/review_run.py tick <审查单> <代号> --report <报告.md> --by <模型>/<代号>__a
    python tools/review_run.py fail <审查单> <代号> --note "为什么没审成"
    python tools/review_run.py issues <审查单>
    python tools/review_run.py fix <审查单> <I编号> --solution "…" [--status planned|implemented|wontfix]
    python tools/review_run.py corrections <审查单>
    python tools/review_run.py new <集目录> --after <上一轮> --changes <改动>
    python tools/review_run.py status|gate|conclude <审查单>
    python tools/review_run.py list <剧目录或集目录>

每轮冻结材料，按名册评分与记录证据。默认最多两轮。审查确认不授予生成权限。
提交视频必须按当批清单另行核验。旧单保留原始记录，不能续审、派发或放行。
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tools"))
from internal_archive import InternalArchive
ROSTER = REPO / ".agents/references/project/review_roster.json"
CHECKLIST = "checklist.json"
RESULT = "结果.md"
SEVERITIES = ("重出", "可剪", "记录", "存疑")
FONT = "fontfile='C\\:/Windows/Fonts/msyh.ttc'"
MEDIA_STAGES = {"take", "cut", "episode", "full"}
STATES = ("进行中", "已完成", "已作废", "已收轮")
CLOSED = {"已收轮"}
SNAP = "materials/snapshot"
MARK = re.compile(r"(✓|✗|✔|✘|通过|不通过|不适用|N/?A)")
VERSION = 5
LEVELS = ("critical", "major", "verify", "minor")
LEVEL_NAME = {"critical": "严重", "major": "主要", "verify": "待核实", "minor": "记录"}
SEV_LEVEL = {"重出": "critical", "可剪": "major", "存疑": "verify", "记录": "minor"}
FIX_STATUS = ("open", "planned", "implemented", "wontfix")
DEFAULT_SCORING = {
    "scale": {"0": "没查或查不了（必须说明原因）", "1": "有问题（问题表里要有对应条目）", "2": "基本没问题，有小瑕疵", "3": "没问题"},
    "evidence_rule": "打 2 或 3 分必须写证据：指到镜头、秒数、图上位置、文件行或计算数字；没有证据的高分按「没查」处理，打不了勾。",
}
DEFAULT_REVIEWERS = [{"slot": "a", "runner": "auto", "model": "auto"}]


def now() -> str:
    return dt.datetime.now().isoformat(timespec="seconds")


def rel(p: Path) -> str:
    try:
        return p.resolve().relative_to(REPO).as_posix()
    except ValueError:
        return p.as_posix()


def sha(p: Path) -> str:
    return hashlib.sha256(InternalArchive.read_bytes(p)).hexdigest()


def is_file(p: Path) -> bool:
    return InternalArchive.exists(p)


def read_text(p: Path) -> str:
    return InternalArchive.read_text(p)


def write_text(p: Path, text: str) -> None:
    InternalArchive.write_text(p, text)


def roster() -> dict:
    return json.loads(ROSTER.read_text(encoding="utf-8"))


def resolve(p: str) -> Path:
    q = Path(p)
    return (q if q.is_absolute() else REPO / q).resolve()


# ---------------------------------------------------------------- 集的结构
def read_json(p: Path) -> dict:
    d = json.loads(read_text(p))
    return d.get("content", d) if isinstance(d, dict) else d


def latest(paths: list[Path]) -> Path | None:
    def ver(p: Path) -> int:
        m = re.search(r"_v(\d+)\.json$", p.name)
        return int(m.group(1)) if m else -1
    return max(paths, key=ver) if paths else None


def layout(ep: Path, selected: list[str] | None = None) -> dict:
    from tools.episode_shots import read_episode

    timeline = read_episode(ep, selected, root=REPO)
    wanted = timeline["scenes"].keys()
    versions = {}
    for key in wanted:
        cut = latest(list((ep / f"scenes/{key}/edit/final").glob("cut_v*.json")))
        if cut:
            versions[key] = int(re.search(r"_v(\d+)", cut.name).group(1))
    ep_cut = latest(list((ep / "edit/final").glob("cut_v*.json")))
    if ep_cut:
        data = json.loads(ep_cut.read_bytes())
        for row in data.get("scenes", []):
            if row.get("scene") in wanted and row.get("cut_version") is not None:
                versions[row["scene"]] = row["cut_version"]
    return {**timeline, "cuts": versions, "episode_cut": ep_cut}


def drama_dir(ep: Path) -> Path:
    return ep.parent.parent if ep.parent.name == "episodes" else ep.parent


def reviews_dir(ep: Path) -> Path:
    return drama_dir(ep) / "_internal" / "reviews"


def image_review_file(ep: Path) -> Path:
    return drama_dir(ep) / "_internal/image_review.json"


def review_images(ep: Path, scenes: list[str]) -> list[Path]:
    images = []
    for sid in scenes:
        shots = ep / "scenes" / sid / "shots"
        images.extend(shots.glob("*/planning/*_first_frame.png"))
        images.extend(shots.glob("*/planning/inserts/*.png"))
    return sorted(images)


def add_image_checks(ep: Path, stage: str, items: list[dict]) -> None:
    path = image_review_file(ep)
    if not path.is_file() or stage not in {"filming", "prompt", "pregen", *MEDIA_STAGES}:
        return
    rule = read_json(path)
    for item in items:
        if item["law"] != "physics":
            continue
        item["method"].append(rule["method"])
        item["method"].append("有 IMG 评分行时逐图写证据，开头标通过、待复核或阻断。待复核或阻断的图打 0 或 1 分。")
        item["rubric"].extend({**row, "critical": True} for row in rule["rubric"])
        if stage not in MEDIA_STAGES:
            for i, image in enumerate(review_images(ep, item["scope"]), 1):
                item["rubric"].append({"id": f"IMG{i}", "name": image.stem, "critical": True,
                    "question": f"查看原图 `{rel(image)}`，逐图给出上述手部检查的可见依据。无手入画说明构图。"})


def fingerprint_files(ep: Path, stage: str, lay: dict) -> list[Path]:
    d = drama_dir(ep)
    files = [ep / "story.json", d / "bible.md"]
    rule = image_review_file(ep)
    if rule.is_file() and stage in {"filming", "prompt", "pregen", *MEDIA_STAGES}:
        files.append(rule)
        if stage not in MEDIA_STAGES:
            files.extend(review_images(ep, lay["order"]))
    if stage in MEDIA_STAGES:
        files += [ep / f"scenes/{s}/edit/final/cut_v{v}.json" for s, v in lay["cuts"].items()]
        if lay["episode_cut"]:
            files.append(lay["episode_cut"])
    return [f for f in files if f.is_file()]


def fingerprint(ep: Path, stage: str, lay: dict, scenes: list[str] | None = None) -> dict[str, str]:
    """Freeze only the shots, selections and formal sources in this review plus common story material."""
    scenes = scenes or lay["order"]
    out = {}
    for sid in scenes:
        blob = json.dumps(lay["scenes"][sid], ensure_ascii=False, sort_keys=True)
        out[rel(ep / "_internal/scene_assets.json") + "#" + sid] = hashlib.sha256(blob.encode()).hexdigest()
        for file in lay["sources"][sid]:
            out[rel(file)] = sha(file)
    for f in fingerprint_files(ep, stage, lay):
        r = rel(f)
        if "/scenes/" in r and not any(f"/scenes/{sid}/" in r for sid in scenes):
            continue
        out[r] = sha(f)
    return out


# ---------------------------------------------------------------- 材料
def ff(args: list[str]) -> None:
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


def sheet(video: Path, a: float, b: float, fps: int, out: Path, w: int = 320, cols: int = 6) -> None:
    n = max(1, math.ceil((b - a) * fps))
    vf = (f"trim=start={a}:end={b},fps={fps},scale={w}:-1,"
          f"drawtext={FONT}:text='%{{pts\\:hms}}':x=6:y=6:fontsize=18:fontcolor=yellow:box=1:boxcolor=black@0.6,"
          f"tile={cols}x{math.ceil(n / cols)}")
    ff(["-i", str(video), "-vf", vf, "-frames:v", "1", "-q:v", "3", str(out)])


def frame(video: Path, t: float, out: Path, w: int = 480) -> None:
    for offset in (0.0, 0.1):
        ff(["-i", str(video), "-ss", f"{max(t - offset, 0):.3f}", "-frames:v", "1", "-vf", f"scale={w}:-1", str(out)])
        if out.is_file():
            return
    raise RuntimeError(f"无法从 {video} 的 {t:.3f} 秒附近抽取接口帧")


def spec_lines(spec: dict) -> list[str]:
    return ["## 分镜规格", *([f"**看点**（这一镜要观众看懂或感到什么；只给审查用，不进 prompt）：{spec['point']}"] if spec.get("point") else []),
            f"**动作**：{spec.get('action')}", f"**走位**：{spec.get('blocking')}", f"**节拍**：{spec.get('beats')}",
            f"**镜头**：{spec.get('camera')}", f"**光线**：{spec.get('lighting')}", f"**台词**：{spec.get('dialogue') or '（无）'}"]


def lines_md(lay: dict, scenes: list[str], out: Path) -> None:
    """母语听感审稿人的唯一材料（follow-up 036）：全集台词按播放顺序，每镜附一句画面说明，不带分镜规格。"""
    out.mkdir(parents=True, exist_ok=True)
    rows = ["# 全集台词（按播放顺序）", "",
            "每镜：镜头 · 时长 · 画面上在发生什么（一句），然后是台词。人物设定见剧 README 与人物卡（盲审只用这里的一句画面说明）。", ""]
    for sid in scenes:
        sc = lay["scenes"][sid]
        rows += [f"## {sid} · {sc.get('location', '')} · {sc.get('time', '')}", ""]
        for spec in sc["shots"]:
            said = [ln.strip() for ln in str(spec.get("dialogue", "")).splitlines() if ln.strip()]
            if said:
                rows += [f"**{sid}_{spec['id']}**（{spec.get('duration')} 秒）— {str(spec.get('action', ''))}",
                         *[f"> {ln}" for ln in said], ""]
    (out / "lines.md").write_text("\n".join(rows), encoding="utf-8")


def junctions_md(lay: dict, scenes: list[str], out: Path) -> None:
    """镜间接点表（chuanyue_yiri follow-up 056）：相邻两镜的结尾 ↔ 开头并排，附 tools/shot_junctions.py 的机检疑点。
    原来连续性（K5）、人物（C7）都有「接得上」的检查项，但材料是一镜一份，没人逐个接点看，EP1 s1 st1→st2 就漏了。"""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from shot_junctions import table
    rows, _ = table([{"id": sid, **lay["scenes"][sid]} for sid in scenes])
    out.mkdir(parents=True, exist_ok=True)
    (out / "junctions.md").write_text(chr(10).join(rows), encoding="utf-8")


def prepare_text(ep: Path, lay: dict, scenes: list[str], out: Path) -> list[str]:
    """Materialize review notes from registered shots, without copying upload media."""
    (out / "shots").mkdir(parents=True, exist_ok=True)
    index = []
    for sid in scenes:
        sc = lay["scenes"][sid]
        index += [f"## {sid} · {sc['location']} · {sc['time']}", f"本场目的：{sc['purpose']}", ""]
        for k, spec in enumerate(sc["shots"], 1):
            key = spec["productionKey"]
            d = out / "shots" / key
            d.mkdir(exist_ok=True)
            paths = [f"- 正式输入：`{spec['promptPath']}`"] if spec.get("promptPath") else ["- 尚未绑定正式输入。"]
            for option in spec.get("alternatives", []):
                paths.append(f"- 对照组 {option['id']}：`{option['promptPath']}`")
            for g in [spec, *spec.get("alternatives", [])]:
                paths.extend(f"- {ref['slot']}：`{ref['path']}`" for ref in g.get("inputs", []) if "path" in ref)
            duration = spec.get("duration", "待核")
            (d / "spec.md").write_text("\n".join([
                f"# {key}（场内第 {k} 个镜头）", "",
                f"- 设计时长：{duration} 秒；出场：{', '.join(spec['cast'])}；单镜",
                f"- 本镜空间：{spec['environment']}　选包：{json.dumps(spec['characterPackages'], ensure_ascii=False)}",
                *paths, "", *spec_lines(spec),
                *["实传台词：" + ln for ln in spec.get("promptDialogue", [])]]), encoding="utf-8")
            index.append(f"- `{key}` {duration}s {str(spec.get('action', ''))[:85]} · `materials/shots/{key}/spec.md`")
        index.append("")
    return index


def prepare_media(ep: Path, lay: dict, scenes: list[str], out: Path) -> list[str]:
    """出片后材料：成片实际用到的那段的 4 fps / 1 fps 拼图与 spec.md；每场镜头接口帧与整场 1 fps。"""
    from tools import scene_cut

    (out / "shots").mkdir(parents=True, exist_ok=True); (out / "scenes").mkdir(exist_ok=True)
    index = []
    for sid in scenes:
        ver = lay["cuts"].get(sid)
        if not ver:
            raise SystemExit(f"{sid} 还没有最终场剪辑，出片类审查要先有 scenes/{sid}/edit/final/cut_vN.json")
        sc = lay["scenes"][sid]; shots = {x["id"]: x for x in sc["shots"]}
        cut, scene_dir = scene_cut.load_cut(
            ep / f"scenes/{sid}/edit/final/cut_v{ver}.json", registered=set(shots))
        index += [f"## {sid} · {sc.get('location', '')} · {sc.get('time', '')}", f"本场目的：{sc.get('purpose', '')}", ""]
        bounds, heard = [], []
        shot_event_counts = {}
        for k, e in enumerate(cut["events"]):
            st = e["shot"]
            shot_event_counts[st] = shot_event_counts.get(st, 0) + 1
            td = scene_cut.take_dir(scene_dir, e, "final")
            video = scene_cut.take_video(td)
            digest = scene_cut.sha256(video)
            if digest != e.get("sha256"):
                raise SystemExit(f"{sid}_{st} 的原片与剪辑决定不符，请重新确认用条")
            part = f"__part{shot_event_counts[st]}" if sum(e["shot"] == st for e in cut["events"]) > 1 else ""
            d = out / "shots" / f"{sid}_{st}{part}"; d.mkdir(exist_ok=True)
            a, b = float(e["in"]), float(e["out"])
            sheet(video, a, b, 4, d / "sheet4.jpg")
            sheet(video, a, b, 1, d / "sheet1.jpg", w=480, cols=4)
            ann = scene_cut.current_annotation(video, digest)
            unknown = scene_cut.ASR_MISSING if ann["asr"] == scene_cut.ASR_MISSING else "（本段无识别结果）"
            words = [w for w in ann.get("words", []) if a - 0.05 <= w["s"] <= b]
            (d / "spec.md").write_text("\n".join([
                f"# {sid} {st}（场内第 {k + 1} 个镜头）", "",
                f"- 视频：`{video}`",
                f"- 成片用的区间：{a:.2f}–{b:.2f} 秒（共 {b - a:.2f} 秒）",
                f"- 送给模型的 prompt：`{td / 'prompt.txt'}`",
                f"- 每秒 4 帧拼图：`{d / 'sheet4.jpg'}`（黄字＝原条时间）", f"- 每秒 1 帧拼图：`{d / 'sheet1.jpg'}`",
                f"- 设计时长：{shots[st].get('duration')} 秒；出场：{', '.join(shots[st].get('cast', []))}", "", *spec_lines(shots[st]), "",
                "## 语音识别（秒数按原条计）",
                " ".join(f"{w['w']}[{w['s']:.2f}-{w['e']:.2f}]" for w in words) or unknown, "",
                f"## 剪辑理由\n{e.get('reason', '')}"]), encoding="utf-8")
            index.append(f"- `{sid}_{st}{part}`：{a:.2f}–{b:.2f}s {str(shots[st].get('action', ''))[:40]}…")
            bounds.append((st, video, a, b))
            heard.append((st, " ".join(w["w"] for w in words if w["s"] >= b - 4) or unknown,
                          " ".join(w["w"] for w in words if w["s"] <= a + 4) or unknown))
        pairs = []
        for i in range(len(bounds) - 1):
            p1, p2 = out / "scenes" / f"_{sid}_{i}_a.png", out / "scenes" / f"_{sid}_{i}_b.png"
            frame(bounds[i][1], bounds[i][3] - 0.06, p1); frame(bounds[i + 1][1], bounds[i + 1][2] + 0.02, p2)
            pairs.append((bounds[i][0], bounds[i + 1][0], p1, p2))
        if len(heard) > 1:   # 接点两侧听到的话（follow-up 056）：台词是不是同一个人接着说，靠接口帧看不出来
            jrows = [f"# {sid} 镜间接点：前一镜最后 4 秒 ↔ 后一镜最初 4 秒（语音识别）", "", f"接口帧见 `{sid}_bounds.jpg`。", ""]
            for x, y in zip(heard, heard[1:]):
                jrows += [f"## {x[0]} → {y[0]}", f"- 前一镜尾：{x[1]}", f"- 后一镜头：{y[2]}", ""]
            (out / "scenes" / f"{sid}_junctions.md").write_text("\n".join(jrows), encoding="utf-8")
        if pairs:
            ins, filt = [], []
            lab = "drawtext=" + FONT + ":text='{}':x=6:y=6:fontsize=22:fontcolor=yellow:box=1:boxcolor=black@0.6"
            for j, (s1, s2, p1, p2) in enumerate(pairs):
                ins += ["-i", str(p1), "-i", str(p2)]
                filt.append(f"[{2*j}:v]{lab.format(s1 + ' 尾')}[a{j}];[{2*j+1}:v]{lab.format(s2 + ' 头')}[b{j}];[a{j}][b{j}]hstack[r{j}]")
            filt.append("".join(f"[r{j}]" for j in range(len(pairs))) + f"vstack=inputs={len(pairs)}[o]" if len(pairs) > 1 else "[r0]null[o]")
            ff([*ins, "-filter_complex", ";".join(filt), "-map", "[o]", "-q:v", "3", str(out / "scenes" / f"{sid}_bounds.jpg")])
            for _, _, p1, p2 in pairs:
                p1.unlink(missing_ok=True); p2.unlink(missing_ok=True)
        sv = ep / f"scenes/{sid}/edit/final/{sid}_final_v{ver}.mp4"
        if sv.is_file():
            dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(sv)],
                                       capture_output=True, text=True).stdout or 0)
            sheet(sv, 0, dur, 1, out / "scenes" / f"{sid}_scene1.jpg", w=400, cols=6)
        index += ["", f"场剪辑成片：`{sv}`；接口帧：`{out / 'scenes' / (sid + '_bounds.jpg')}`；整场每秒 1 帧：`{out / 'scenes' / (sid + '_scene1.jpg')}`", ""]
    return index


def snapshot(ep: Path, lay: dict, scenes: list[str], run: Path) -> dict[str, dict]:
    """修复页的「修复前」（用户 2026-11-08）：被审的每场分镜（filming_<场>.json）、每镜正式输入原文（prompts/<场>_<镜>.txt）、
    每镜首帧的路径与 sha256（first_frames.json）。只存文字与哈希，图本身留在各镜 planning/ 与其归档目录里。"""
    out = run / SNAP
    (out / "prompts").mkdir(parents=True, exist_ok=True)
    frames: dict[str, dict] = {}
    for sid in scenes:
        sc = lay["scenes"].get(sid)
        if not sc:
            continue
        (out / f"filming_{sid}.json").write_text(json.dumps(sc, ensure_ascii=False, indent=1), encoding="utf-8")
        for spec in sc.get("shots", []):
            st = spec["id"]; sd = ep / f"scenes/{sid}/shots/{st}"
            if spec.get("promptPath"):
                shutil.copyfile(REPO / spec["promptPath"], out / "prompts" / f"{sid}_{st}.txt")
            img = sd / "planning" / f"{st}_first_frame.png"
            if img.is_file():
                frames[f"{sid}_{st}"] = {"path": rel(img), "sha256": sha(img),
                                         "mtime": dt.datetime.fromtimestamp(img.stat().st_mtime).isoformat(timespec="seconds")}
    (out / "first_frames.json").write_text(json.dumps(frames, ensure_ascii=False, indent=1), encoding="utf-8")
    return frames


# ---------------------------------------------------------------- 生成审查单
def partition(kind: str, scenes: list[str]) -> list[list[str]]:
    if kind == "pairs" and len(scenes) > 2:
        return [scenes[i:i + 2] for i in range(0, len(scenes), 2)]
    if kind == "halves" and len(scenes) > 3:
        h = math.ceil(len(scenes) / 2)
        return [scenes[:h], scenes[h:]]
    return [scenes]


R_TEXT_V5 = "复核上一轮：previous.md 里本类别的每个问题（I 编号），逐条写是否已改好；在「## 评分表」写一行 `- R <分> 证据：…`"


def rubric_of(spec: dict) -> list[dict]:
    """v5 评分维度；名册没写 rubric 的法则退回到 must（每条必查项当一维）。"""
    if spec.get("rubric"):
        return [{"id": r["id"], "name": r.get("name", r["id"]), "question": r.get("question", ""), "critical": bool(r.get("critical"))}
                for r in spec["rubric"]]
    return [{"id": m["id"], "name": m["text"].split("：")[0][:16], "question": m["text"], "critical": False} for m in spec.get("must", [])]


def cast_map(ep: Path, lay: dict, scenes: list[str]) -> list[tuple[str, str, list[str]]]:
    """角色立场审查（chuanyue_yiri follow-up 063）：每个出场的有卡人物 → (键, 名字, 出现的场)；有路人的镜头另成一组「路人」。"""
    names = {k: name for sid in scenes for spec in lay["scenes"][sid]["shots"]
             for k, name in spec.get("cast_names", {}).items()}
    seen: dict[str, list[str]] = {}
    extras: list[str] = []
    for sid in scenes:
        for sh in lay["scenes"][sid]["shots"]:
            for c in sh.get("cast", []):
                base = c
                if sid not in seen.setdefault(base, []):
                    seen[base].append(sid)
            if sh.get("extras") and sid not in extras:
                extras.append(sid)
    out = [(k, names.get(k, k), v) for k, v in sorted(seen.items(), key=lambda kv: int(re.sub(r"\D", "", kv[0]) or 0))]
    return out + ([("extras", "路人与群众", extras)] if extras else [])


def role_history(ep: Path, key: str) -> list[str]:
    """前几集里这个人物出现的每一镜（台词与动作开头），给角色立场审稿人对照跨集一致（chuanyue_yiri follow-up 064）。"""
    rows: list[str] = []
    for prev in sorted(d for d in ep.parent.iterdir() if d.is_dir() and d.name < ep.name
                       and (d / "_internal/scene_assets.json").is_file()):
        scenes = layout(prev)["scenes"]
        hits = [(sid, sh) for sid, sc in scenes.items() for sh in sc["shots"] if key in sh.get("cast", [])]
        if hits:
            rows += [f"## 前几集的你 · {prev.name}（{len(hits)} 镜，只列台词与动作开头）", ""]
            rows += [f"- {sid}_{sh['id']}：{str(sh.get('action', ''))[:160]}… ｜台词：{sh.get('dialogue') or '（无）'}" for sid, sh in hits]
            rows.append("")
    return rows


def roles_md(ep: Path, lay: dict, scenes: list[str], out: Path) -> None:
    """每个角色一份第一人称材料 materials/roles/<键>.md：他出现的每一镜，同框的人、全部台词、动作与节拍原文。"""
    (out / "roles").mkdir(parents=True, exist_ok=True)
    for key, name, _ in cast_map(ep, lay, scenes):
        cards = {card["package"]: card for sid in scenes for sh in lay["scenes"][sid]["shots"]
                 if (card := sh.get("cast_cards", {}).get(key))}
        rows = [f"# 你是 {name}" + (f"（{key}）" if key != "extras" else "（画面里所有路人）"), ""]
        for pid, card in cards.items():
            rows.append(f"人物包 `{pid}` · {card['version']} · " +
                        (f"人物卡 `{card['path']}`" if card["path"] else "人物卡待补，不能验收"))
        rows += ["",
                "下面按播放顺序列出你出现的每一镜。只用「你此刻知道的事」判断：剧情需要什么、作者写的心理说明，都不算你的理由。", ""]
        rows += role_history(ep, key) if key != "extras" else []
        for sid in scenes:
            sc = lay["scenes"][sid]
            for sh in sc["shots"]:
                cast = sh.get("cast", [])
                if (key == "extras" and not sh.get("extras")) or (key != "extras" and key not in cast):
                    continue
                rows += [f"## {sid}_{sh['id']} · {sc.get('location', '')} · {sc.get('time', '')}",
                         f"- 人物包：{sh['characterPackages'][name]}" if key != "extras" else "- 按本镜的路人身份代入。",
                         f"- 同框：{', '.join(cast) or '（无有卡人物）'}" + (f"；路人 {sh['extras']} 个" if sh.get("extras") else ""),
                         f"- 动作：{sh.get('action', '')}", f"- 节拍：{sh.get('beats', '')}", f"- 台词：{sh.get('dialogue') or '（无）'}", ""]
        (out / "roles" / f"{key}.md").write_text(chr(10).join(rows), encoding="utf-8")


ROLE_QUESTIONS = ("逐镜、逐拍用第一人称回答：我在哪、面对的是谁（他是什么人、懂不懂我的话）、我此刻知道什么、想要什么；"
                  "然后看分镜给我写的——①我说的话（措辞、长短、语种、音量）面对这个人合不合适、他能不能明白我要什么；"
                  "②我的手和身体（手势、姿态、距离）合不合我的身份、对方的身份和场合；③我的表情和强度合不合处境（不过演）；"
                  "④我看谁、什么时候看；⑤别人对我说话、做动作时，我会怎么回应、多快；⑥我做的每件事我自己知道为什么，不是为了剧情。"
                  "每一条不合适的都写出「此刻的我会怎么说 / 怎么做」。")


def build_items(stage: str, scenes: list[str], ros: dict, loop: int,
                cast: list[tuple[str, str, list[str]]] | None = None) -> list[dict]:
    items = []
    for law in ros["stages"][stage]["laws"]:
        spec = ros["laws"][law]
        roles = cast if spec.get("partition") == "cast" else None
        parts = [r[2] for r in roles] if roles else partition(spec.get("partition", "whole"), scenes)
        if roles is not None and not roles:
            continue
        for i, part in enumerate(parts):
            iid = (f"{law}_{roles[i][0]}" if roles else law if len(parts) == 1 else f"{law}_{chr(65 + i)}")
            must = [dict(m) for m in spec.get("must", [])]
            if loop > 1:
                must.append({"id": "R", "text": R_TEXT_V5})
            it = {"id": iid, "law": law, "law_name": spec["name"], "color": spec.get("color", "#64748b"),
                  "scope": part, "checks": spec["checks"], "how": spec.get("how", ""), "blind": bool(spec.get("blind")),
                  **({"blind_note": spec["blind_note"]} if spec.get("blind_note") else {}),
                  "must": must, "status": "pending", "report": f"reports/{iid}.md", "prompt": f"items/{iid}.md"}
            if roles:
                key, name = roles[i][0], roles[i][1]
                me = ("画面里所有路人与群众（每个按自己的身份代入）" if key == "extras" else f"「{name}」（{key}）")
                it["role"] = key
                it["checks"] = f"你就是{me}。{ROLE_QUESTIONS} 材料：`materials/roles/{key}.md`（你出现的每一镜）。 " + it["checks"]
                it["law_name"] = f"{spec['name']}·{name}"
            reviewers = spec.get("reviewers") or DEFAULT_REVIEWERS
            if len(reviewers) != 1 or reviewers[0].get("slot") != "a":
                raise ValueError("每项审查仅接受一位当前运行时的独立审稿人")
            it.update(what=(it["checks"] if roles else spec.get("what", "")), problem=spec.get("problem", ""), method=list(spec.get("method", [])),
                      model_why=spec.get("model_why", ""), rubric=rubric_of(spec), report=f"reconcile/{iid}.md",
                      ticked_by="", ticked_by_list=[], findings={s: 0 for s in SEVERITIES}, rows=0,
                      slots={r["slot"]: {"slot": r["slot"], "runner": r["runner"], "model": r["model"], "status": "pending",
                                         "report": f"reports/{iid}__{r['slot']}.md", "prompt": f"items/{iid}__{r['slot']}.md",
                                         "agents": []} for r in reviewers})
            items.append(it)
    return items


def scoring_lines(scoring: dict) -> list[str]:
    sc = scoring or DEFAULT_SCORING
    return ["评分（0–3 分）：", *[f"- **{k}**：{v}" for k, v in sorted((sc.get("scale") or DEFAULT_SCORING["scale"]).items())],
            f"- 证据规则：{sc.get('evidence_rule', DEFAULT_SCORING['evidence_rule'])}（证据至少 8 个字）"]


def brief_text(ep: Path, stage_name: str, run: Path, media: bool, known: str, loop: int, max_loops: int,
               scoring: dict | None = None) -> str:
    d = drama_dir(ep)
    head = (d / "README.md").read_text(encoding="utf-8").splitlines()[0].lstrip("# ") if (d / "README.md").is_file() else d.name
    mat = (["- 每镜 `materials/shots/<productionKey>/`：`spec.md`（分镜规格、视频路径、成片用的区间、语音识别、剪辑理由）、`sheet4.jpg`（每秒 4 帧）、`sheet1.jpg`（每秒 1 帧）。",
            "- 每场 `materials/scenes/<场>_bounds.jpg`（镜头接口）、`<场>_junctions.md`（接点两侧各 4 秒听到的话）与 `<场>_scene1.jpg`（整场每秒 1 帧）。",
            "- 镜间接点表 `materials/junctions.md`：分镜里每个接点上一镜结尾 ↔ 下一镜开头，带机检疑点（⚠ 重新开场类、ℹ 视角来源切换）。"]
           if media else ["- 每镜 `materials/shots/<productionKey>/spec.md`：分镜规格、所选角色包、正式输入原文及各试拍与实传参考。未绑定的镜头须标明缺项。",
                          "- 镜间接点表 `materials/junctions.md`：每个接点上一镜结尾 ↔ 下一镜开头，带机检疑点（⚠ 重新开场类、ℹ 视角来源切换）。",
                          "- 出片前审查看的是**文字与参考图**：做不到、会出错、前后矛盾的写法都要报，因为它们一定会变成画面错误。"])
    again = ([f"- 这是第 {loop} 轮（最多 {max_loops} 轮）。上一轮的问题在 `previous.md`，这轮改了什么在 `changes.md`；必查项 R 要逐条复核。"] if loop > 1 else [])
    return "\n".join([
        f"# 审稿说明（{head} · {ep.name} · {stage_name} · 第 {loop} 轮）", "",
        "所有审稿人共用，先读完。审查单目录：`" + str(run) + "`（下文相对路径都相对它）。", "",
        "## 材料", "- 总索引：`materials/index.md`。", *mat, *again,
        f"- 集目录 `{ep}`，系列规则 `{d / 'bible.md'}`，故事稿 `{ep / 'story.md'}`（结构化版 `story.json`）。按 `{ep / '_internal/scene_assets.json'}` 的逐镜选包在 `{d / '_internal/asset_registry.json'}` 核对人物与环境。",
        "- 需要时可用 ffmpeg 另抽帧或放大裁切，**只写到你自己的目录** `work/<你的代号>/`。", "",
        "## 已知、不用报告", known or "（无）", "",
        "## 规则",
        "- **只读**：不改仓库里任何文件（本审查单目录下你自己的报告与 work 目录除外），不调用任何收费服务，不提交生成。",
        "- **只管你自己那条法则**；顺手看到别的问题列在最后「其他」里，一句话。",
        "- 拿不准写「存疑」并说明怎么核实；证据必须指到镜头、秒数、拼图第几格或文件行。",
        "- 既报产物的错，也报「分镜 / prompt / 规则源本身的问题」。", "",
        "## 审稿与评分（单审）",
        "- 每个审稿项只有一位当前会话运行时的独立审稿人（a 位，Kimi 或 Codex 二选一），没有第二位、也没有裁决人复核；"
        "拿不准的写「存疑」并说明怎么核实，不要因为没人复核就放宽。", *scoring_lines(scoring or {}), "",
        "## 报告格式（缺一不能打勾）",
        "1. `## 评分表`：任务书里每个评分维度一行：`- <维度编号> <0–3> 证据：<镜头·秒数·图上位置·文件行·计算数字>`，"
        "例如 `- P1 1 证据：s3_st2 自拍却双手掰面包（见问题表）`、`- P4 3 证据：s1_st1–st5 首帧放大，手里都有支撑`。"
        "可写「3分」、全角冒号；打 0 分写 `原因：…`。复核轮另写一行 `- R <分> 证据：…`（复核上一轮）。",
        "2. 问题表，每个问题一行，按严重度排序（打 1 分的维度在这里必须有对应条目，「法则·子类」写维度编号）：", "",
        "| 镜头 | 原条秒数 | 法则·子类 | 严重度 | 本该哪关抓到 | 证据 | 建议改动 |", "|---|---|---|---|---|---|---|", "",
        "   严重度：重出 / 可剪 / 记录 / 存疑。本该哪关：① 故事 / ② 分镜文字 / ③ prompt 或首帧 / ④ 模型随机 / 规则源。",
        "   建议改动要标「便宜」（改文字、出图、改工具即可）或「要积分」（必须重出视频）。",
        "   全部没问题时不写空表，写一行「结论：无问题」。",
        "3. 「整体观察」（≤10 行）。",
        "4. **最后一步打勾**：自己运行任务书里的 `tick` 命令，看到「已打勾」才算完成；被拒就按提示改报告再打。",
        "5. 给调用你的人回 300 字以内摘要：最低分的维度、最严重的 5 条、报告路径、打勾结果。"])


def rubric_lines(it: dict, loop: int) -> list[str]:
    out = [f"- **{r['id']}** {r['name']}：{r['question']}" + ("（**关键维度**：≤1 分即严重问题）" if r.get("critical") else "")
           for r in it["rubric"]]
    if loop > 1:
        out.append(f"- **R** 复核上一轮：{R_TEXT_V5.split('：', 1)[1]}")
    return out


def tick_cmd(run: Path, it: dict, slot: str) -> str:
    s = it["slots"][slot]
    return (f"python tools/review_run.py tick \"{run}\" {it['id']} --slot {slot} --report \"{run / s['report']}\" "
            f"--by \"{s['model']}/{it['id']}__{slot}\"")


def slot_prompt(it: dict, slot: str, run: Path, stage_name: str, scoring: dict, loop: int) -> str:
    """给当项唯一独立审稿人的材料、评分规则与本人打勾命令。"""
    s = it["slots"][slot]
    scope = "、".join(it["scope"]) if it["scope"] else "全部"
    blind = ("\n" + it.get("blind_note", "**你是观众视角：不要读任何 spec.md、story、index 或分镜规格**，只看成片画面、听台词。")
             if it["blind"] else "")
    mats = (["- 只读 `materials/lines.md`（盲审，别的材料都不读）。"] if it["law"] == "native_ear" else
            ["- 只用给观众的成片材料（拼图、成片），不读规格。"] if it["blind"] else
            ["- 总索引 `materials/index.md`；每镜 `materials/shots/<productionKey>/spec.md`（及拼图）；全集台词 `materials/lines.md`。",
             "- 集目录、bible、故事稿、人物卡、场景卡路径见 BRIEF.md「材料」。"])
    if loop > 1:
        mats.append("- 上一轮问题清单 `previous.md`、这轮改动 `changes.md`：评分表里 R 一行逐条复核。")
    codex = s["runner"] == "codex"
    finish = ["审完最后一步自己打勾（必须是你自己，不是调用你的人）：", f"`{tick_cmd(run, it, slot)}`",
              "（在仓库根目录 C:\\workspace\\micro-drama-platform 运行；`--by` 的模型名写你实际的模型。）"]
    return "\n".join([
        f"你是独立审稿人 **{it['id']}__{slot}**（{slot} 位 · {s['runner']} · {s['model']}），只管「{it['law_name']}」这一类。阶段：{stage_name}。",
        f"先完整读审稿说明：`{run / 'BRIEF.md'}`，严格按它的规则和报告格式做。{blind}",
        f"这一项只有你一位审稿人（{s['runner']} 单审）。拿不准的写「存疑」并说明怎么核实。", "",
        "## 这一类是什么", it.get("what") or it["checks"], *([f"\n想解决的问题：{it['problem']}"] if it.get("problem") else []),
        *([f"\n为什么由这类模型审：{it['model_why']}"] if it.get("model_why") else []), "",
        f"## 范围\n{scope}", "", "## 材料", *mats, "",
        f"## 要查什么\n{it['checks']}", "", f"## 怎么查\n{it['how']}", "",
        "## 审法（按步骤做）", *[f"{k}. {m}" for k, m in enumerate(it.get("method") or [], 1)], "",
        "## 评分维度（报告「## 评分表」里每维一行：`- <编号> <0–3> 证据：…`）", *rubric_lines(it, loop), "",
        *scoring_lines(scoring), "- 打 1 分：问题表里必须有对应条目；打 0 分：写 `原因：` 说明为什么查不了。", "",
        f"报告写到：`{run / s['report']}`", "", *finish,
        *([f"- 你在 Codex 里跑（`codex exec` 跑这份任务书）。"] if codex else [])])


def overview_prompt(it: dict, run: Path, stage_name: str, loop: int) -> str:
    s = it["slots"]["a"]
    return "\n".join([f"# 审稿项 {it['id']}（{it['law_name']} · {stage_name}）", "",
                      f"范围：{'、'.join(it['scope']) or '全部'}。独立单审。",
                      f"- 任务书：`{s['prompt']}`", *rubric_lines(it, loop),
                      f"- 打勾：`{tick_cmd(run, it, 'a')}`", ""])


CN_NUM = "零一二三四五六七八九十"


def scope_label(scenes: list[str], order: list[str]) -> str:
    """审查范围的人话写法（用户 2026-11-08：看不出哪张是最新的）：全集 / 场一 / 场二到场八 / 场一、场三。"""
    if any("_s" in sid for sid in scenes):
        return "全集" if sorted(scenes) == sorted(order) else "、".join(scenes)
    nums = sorted(int(re.sub(r"\D", "", s) or 0) for s in scenes)
    cn = lambda n: "场" + (CN_NUM[n] if 0 <= n <= 10 else str(n))
    if not scenes or sorted(scenes) == sorted(order):
        return "全集"
    if len(nums) > 2 and nums == list(range(nums[0], nums[0] + len(nums))):
        return f"{cn(nums[0])}到{cn(nums[-1])}"
    return "、".join(cn(n) for n in nums)


def run_title(ep: str, scenes: list[str], order: list[str], stage_name: str, loop: int, ts: str, attempt: int = 1) -> str:
    """名字里带范围、第几次审查（同一范围开过几条审查链）、轮次和开单时间：ep01 · 场一 · 出片前（第 2 次）第 1 轮 · 11-08 15:32。"""
    when = f"{ts[4:6]}-{ts[6:8]} {ts[9:11]}:{ts[11:13]}" if len(ts) >= 13 else ts
    stage = stage_name.split("（")[0] + (f"（第 {attempt} 次）" if attempt > 1 else "")
    return f"{ep} · {scope_label(scenes, order)} · {stage} 第 {loop} 轮 · {when}"


def chain_attempt(reviews: Path, episode: str, stage: str, scenes: list[str], chain: str) -> int:
    """同一集、同一阶段、同一范围的第几条审查链（按链的开单时间排）。"""
    starts = {}
    for f in reviews.glob("*/checklist.json"):
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        if d.get("episode") == episode and d.get("stage") == stage and sorted(d.get("scenes", [])) == sorted(scenes):
            c = d.get("chain") or d.get("id")
            starts[c] = min(starts.get(c, d.get("created_at", "")), d.get("created_at", ""))
    starts.setdefault(chain, "9999")
    return sorted(starts, key=lambda c: starts[c]).index(chain) + 1


def cmd_new(a: argparse.Namespace) -> int:
    import review_runtime
    runner = review_runtime.resolve(getattr(a, "runner", "auto"))
    ep = resolve(a.target)
    ros = review_runtime.single_roster(roster(), runner); max_loops = int(ros.get("max_loops", 2))
    prev, prev_run, loop, chain, prev_issues = None, None, 1, None, None
    if a.after:
        prev_run = resolve(a.after); prev = load(prev_run)
        require_current(prev)
        if prev.get("state") not in {"已完成", "已收轮"}:
            raise SystemExit(f"上一轮还没审完（{prev.get('state')}）：先让所有审稿人打勾，再开下一轮。")
        if broken := report_errors(prev_run, prev):
            raise SystemExit("上一轮审稿证据缺失或已变：" + "、".join(broken))
        loop, chain = int(prev.get("loop", 1)) + 1, prev.get("chain", prev["id"])
        if loop > max_loops:
            raise SystemExit(f"已经审了 {max_loops} 轮，不再循环：对最后一轮运行 conclude 记下结论。")
        prev_issues = write_issues(prev_run, prev)
        blocking = [i for i in prev_issues if i["level"] in ("critical", "major") and not resolved(i)]
        if blocking:
            raise SystemExit(f"上一轮还有 {len(blocking)} 个严重 / 主要问题没处理完（要 implemented，或 wontfix 并写理由），不能开下一轮：\n  " +
                             "\n  ".join(f"{i['id']} [{i['level']}·{i['status']}] {i['category']} {i['dimension']} {'、'.join(i['shots'])}：{i['problem'][:50]}"
                                         for i in blocking[:12]) +
                             f"\n  先 `python tools/review_run.py fix {rel(prev_run)} <I编号> --solution \"…\" --status implemented` 记下方案并实施。")
        if not a.changes and not any(i.get("solution") for i in prev_issues or []):
            raise SystemExit("开下一轮必须用 --changes 写明这轮之后改了什么（文件路径或一段文字），或先用 fix 给问题清单记下方案。")
        a.stage = a.stage or prev["stage"]
        a.scenes = a.scenes or ",".join(prev["scenes"])
        a.known = a.known or prev.get("known", "")
        ep = REPO / prev["target"]
    if not a.stage:
        raise SystemExit("要给 --stage（或用 --after 接上一轮）")
    if a.stage not in ros["stages"]:
        raise SystemExit(f"不认识的阶段 {a.stage}；可选：{'、'.join(ros['stages'])}")
    try:
        lay = layout(ep, a.scenes.split(",") if a.scenes else None)
    except (ValueError, KeyError, OSError, TypeError, IndexError) as err:
        raise SystemExit(f"开单失败，须核对分集场号、分镜、选包和正式输入：{err}") from err
    scenes = list(lay["scenes"])
    ts = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    rid = f"{ep.name}_{ts}_{a.stage}_r{loop}"
    run = reviews_dir(ep) / rid
    (run / "reports").mkdir(parents=True); (run / "items").mkdir(); (run / "work").mkdir()
    (run / ".gitignore").write_text("work/\nmaterials/**/*.jpg\nmaterials/**/*.png\n", encoding="utf-8")
    media = a.stage in MEDIA_STAGES
    stage_name = ros["stages"][a.stage]["name"]
    if not a.no_materials:
        index = prepare_media(ep, lay, scenes, run / "materials") if media else prepare_text(ep, lay, scenes, run / "materials")
        lines_md(lay, scenes, run / "materials")
        junctions_md(lay, scenes, run / "materials")
        roles_md(ep, lay, scenes, run / "materials")
        index = ["全集台词按播放顺序：`materials/lines.md`（母语听感审稿人只读这一份）",
                 "镜间接点表：`materials/junctions.md`（上一镜结尾 ↔ 下一镜开头，带机检疑点；连续性、人物、台词审稿人逐个接点判）", "", *index]
        (run / "materials/index.md").write_text("\n".join([f"# {ep.name} 审查材料索引", "", "场顺序：" + " → ".join(scenes), "", *index]), encoding="utf-8")
    snapshot(ep, lay, scenes, run)
    changes = ""
    if prev is not None:
        user = ""
        if a.changes:
            cp = Path(a.changes)
            user = cp.read_text(encoding="utf-8") if cp.is_file() else a.changes
        changes = changes_from_issues(prev_issues, user) if prev_issues is not None else user
        (run / "changes.md").write_text(f"# 第 {loop - 1} 轮之后改了什么\n\n{changes}\n", encoding="utf-8")
        (run / "previous.md").write_text(previous_from_issues(prev_run, prev, prev_issues), encoding="utf-8")
    items = build_items(a.stage, scenes, ros, loop, cast=cast_map(ep, lay, scenes))
    add_image_checks(ep, a.stage, items)
    scoring = ros.get("scoring") or DEFAULT_SCORING
    (run / "BRIEF.md").write_text(brief_text(ep, stage_name, run, media, a.known or "", loop, max_loops, scoring), encoding="utf-8")
    for it in items:
        (run / it["prompt"]).write_text(overview_prompt(it, run, stage_name, loop), encoding="utf-8")
        for slot in it["slots"]:
            (run / it["slots"][slot]["prompt"]).write_text(slot_prompt(it, slot, run, stage_name, scoring, loop), encoding="utf-8")
    data = {"version": VERSION, "scoring": scoring,
            "id": rid, "chain": chain or rid, "loop": loop, "max_loops": max_loops, "parent": rel(prev_run) if prev_run else "",
            "title": a.title or run_title(ep.name, scenes, lay["order"], stage_name, loop, ts,
                                           chain_attempt(reviews_dir(ep), ep.name, a.stage, scenes, chain or rid)), "target": rel(ep), "episode": ep.name,
            "stage": a.stage, "stage_name": stage_name, "gate_stage": bool(ros["stages"][a.stage].get("gate")),
            "scenes": scenes, "created_at": now(), "author": a.author or runner, "known": a.known or "", "changes": changes,
            "roster_sha": sha(ROSTER), "materials": fingerprint(ep, a.stage, lay, scenes), "fp_scope": "scenes", "items": items, "state": "进行中", "log": []}
    save(run, data)
    if prev is not None:
        prev["child"] = rel(run); save(prev_run, prev)
    print(f"审查单已生成：{rel(run)}（第 {loop}/{max_loops} 轮，{len(items)} 位审稿人）")
    for it in items:
        print(f"  [ ] {it['id']:<14} {it['law_name']}  范围：{'、'.join(it['scope'])}  评分 {len(it.get('rubric') or it['must'])} 维  任务书：{rel(run / it['prompt'])}")
        for slot, s in (it.get("slots") or {}).items():
            print(f"        {slot} 位 {s['runner']:<6} {s['model']:<18} {rel(run / s['prompt'])}")
    return 0


# ---------------------------------------------------------------- 打勾、状态、收轮、确认
def current_review(data: dict) -> bool:
    """Only a complete current single-review format can enter the active workflow."""
    return (data.get("version") == VERSION and bool(data.get("items"))
            and all(set(it.get("slots") or {}) == {"a"} and not it.get("judge")
                    and it["slots"]["a"].get("runner") in {"kimi", "codex"}
                    for it in data["items"]))


def require_current(data: dict) -> None:
    if not current_review(data):
        raise SystemExit("历史审查单只读，请按当前材料新开独立单审。")


def load(run: Path) -> dict:
    p = run / CHECKLIST
    if not p.is_file():
        raise SystemExit(f"{run} 不是审查单目录（没有 {CHECKLIST}）")
    return json.loads(p.read_text(encoding="utf-8"))


def save(run: Path, data: dict) -> None:
    """原子写：先写临时文件再替换（follow-up 036：几十个审稿人同时打勾时，直接覆盖写把 checklist.json 写坏过）。"""
    import os
    tmp = run / (CHECKLIST + f".{os.getpid()}.tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    for _ in range(50):
        try:
            os.replace(tmp, run / CHECKLIST); break
        except PermissionError:          # Windows：别的进程正在读，稍等再换
            import time; time.sleep(0.1)
    else:
        os.replace(tmp, run / CHECKLIST)
    if data.get("kind") == "edu_lines":
        import edu_review
        edu_review.persist_runtime(run, data)


class RunLock:
    """同一张审查单的命令串行执行：读 → 改 → 写之间不让别的进程插进来（follow-up 036）。"""
    def __init__(self, run: Path, timeout: float = 300.0):
        self.path, self.timeout, self.fd = run / ".lock", timeout, None

    def __enter__(self):
        import os, time
        start = time.time()
        while True:
            try:
                self.fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY); os.write(self.fd, str(os.getpid()).encode()); return self
            except FileExistsError:
                try:
                    if time.time() - self.path.stat().st_mtime > 600:   # 死锁兜底：持锁进程早已不在
                        self.path.unlink(missing_ok=True); continue
                except FileNotFoundError:
                    continue
                if time.time() - start > self.timeout:
                    raise SystemExit(f"审查单正被别的命令占用（{self.path}），等了 {int(self.timeout)} 秒仍没释放")
                time.sleep(0.2)

    def __exit__(self, *exc):
        import os
        if self.fd is not None:
            os.close(self.fd)
        try:
            self.path.unlink()
        except FileNotFoundError:
            pass


def stale_files(data: dict) -> list[str]:
    if data.get("kind") in {"edu_lines", "hotspot_research"}:
        return sorted(p for p, expected in data.get("materials", {}).items()
                      if not (REPO / p).is_file() or sha(REPO / p) != expected)
    ep = REPO / data["target"]
    scenes = data.get("scenes")
    try:
        cur = fingerprint(ep, data["stage"], layout(ep, scenes), scenes)
    except (OSError, ValueError, TypeError, KeyError, IndexError) as err:
        return [f"分镜或正式输入已失效：{err}"]
    old = data.get("materials", {})
    return sorted(k for k in set(old) | set(cur) if old.get(k) != cur.get(k))


def parse_report(text: str) -> tuple[dict[str, int], int, bool]:
    counts = {s: 0 for s in SEVERITIES}
    rows, header = 0, None
    prev_table = False
    for line in text.splitlines():
        if not line.startswith("|"):
            prev_table = False
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if "严重度" in cells:
            header = cells.index("严重度"); prev_table = True; continue
        if not prev_table:          # 新的一张表（没有「严重度」列，如道具状态表）：不算问题行（follow-up 036）
            header = None
        prev_table = True
        if header is None or set(line.replace("|", "").strip()) <= set("-: "):
            continue
        if len(cells) > header:
            rows += 1
            for s in SEVERITIES:
                if s in cells[header]:
                    counts[s] += 1; break
    clean = bool(re.search(r"^\s*结论[:：]\s*无问题", text, re.M))
    return counts, rows, clean


ROW_KEYS = (("shot", "镜头"), ("sec", "秒"), ("sub", "法则"), ("sev", "严重度"), ("gate", "哪关"), ("evidence", "证据"), ("fix", "建议"))


def parse_rows(text: str) -> list[dict]:
    """含「严重度」列的问题表里的每一行（与 parse_report 计数同一套规则），按表头取镜头、子类、严重度、证据、建议改动。"""
    out, header, cols, prev_table = [], None, [], False
    for line in text.splitlines():
        if not line.startswith("|"):
            prev_table = False
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if "严重度" in cells:
            header, cols, prev_table = cells.index("严重度"), cells, True; continue
        if not prev_table:
            header = None
        prev_table = True
        if header is None or set(line.replace("|", "").strip()) <= set("-: ") or len(cells) <= header:
            continue
        row = {"raw": "| " + " | ".join(cells) + " |", "cells": cells}
        for key, word in ROW_KEYS:
            k = next((i for i, c in enumerate(cols) if word in c), None)
            row[key] = cells[k] if k is not None and k < len(cells) else ""
        row["sev"] = next((s for s in SEVERITIES if s in row["sev"]), row["sev"])
        out.append(row)
    return out


def section(text: str, title: str) -> str:
    m = re.search(rf"^#+\s*{title}\s*$(.*?)(?=^#+\s|\Z)", text, re.M | re.S)
    return m.group(1) if m else ""


def parse_scores(body: str, ids: list[str]) -> tuple[dict[str, dict], list[str]]:
    """评分表 / 裁决行：`- P1 3 证据：…`、`- P1：2分 证据: …`、`- P4 0 原因：…`。返回（{编号: {score, evidence}}, 缺的编号）。"""
    got, missing = {}, []
    lines = body.splitlines()
    for d in ids:
        pat = re.compile(rf"^\s*(?:[-*+]|\d+\.)?\s*[*_`]*{re.escape(d)}(?![A-Za-z0-9])[*_`]*\s*[:：]?\s*[*_`]*(\d+)\s*分?[*_`]*(.*)$")
        m = next((pat.match(ln) for ln in lines if pat.match(ln)), None)
        if not m:
            missing.append(d); continue
        rest = m.group(2)
        ev = re.search(r"(?:证据|原因|理由|说明)\s*[:：]\s*(.*)$", rest)
        got[d] = {"score": int(m.group(1)), "evidence": (ev.group(1) if ev else rest).strip(" \t-—:：|*")}
    return got, missing


def parse_must(text: str, must: list[dict]) -> tuple[dict[str, str], list[str]]:
    """「## 必查项」一节里每个编号的 ✓/✗；返回（结果, 缺的编号）。"""
    m = re.search(r"^#+\s*必查项\s*$(.*?)(?=^#+\s|\Z)", text, re.M | re.S)
    body = m.group(1) if m else ""
    got, missing = {}, []
    for it in must:
        key = re.escape(it["id"])
        lines = body.splitlines()   # 先找以编号开头的行（「- R ✓」），再退回到行内任意位置的整词编号；「R」不能配到「Riley」（follow-up 036）
        line = next((ln for ln in lines if re.match(rf"^\s*(?:[-*+]|\d+\.)?\s*[*_`]*{key}(?![A-Za-z0-9])", ln)), None)             or next((ln for ln in lines if re.search(rf"(?<![A-Za-z0-9]){key}(?![A-Za-z0-9])", ln)), None)
        mark = MARK.search(line or "")
        if not mark:
            missing.append(it["id"]); continue
        got[it["id"]] = "✓" if mark.group(1) in {"✓", "✔", "通过"} else "—" if mark.group(1) in {"不适用", "N/A", "NA"} else "✗"
    return got, missing


def cmd_tick(a: argparse.Namespace) -> int:
    run = resolve(a.run); data = load(run)
    it = next((x for x in data["items"] if x["id"] == a.item), None)
    if not it:
        raise SystemExit(f"审查单里没有审稿人 {a.item}；有：{'、'.join(x['id'] for x in data['items'])}")
    if data.get("state") in CLOSED:
        raise SystemExit("这张审查单已收轮，不能再打勾；要重审请开下一轮。")
    if data.get("kind") == "edu_lines":
        import edu_review
        return edu_review.tick_slot(a, run, data, it)
    return tick_slot(a, run, data, it)


def check_identity(by: str, data: dict, expect: str) -> None:
    if not by or by.lower() in {"author", "作者"} or by == data.get("author") or by.split("/")[-1] != expect:
        raise SystemExit(f"打勾被拒：--by 必须是审稿人自己的身份「<模型>/{expect}」，作者（{data.get('author')}）不能替审稿人打勾。")


def validate_scores(text: str, dims: list[str], rows: int, title: str = "评分表") -> dict[str, dict]:
    body = section(text, title)
    got, missing = parse_scores(body, dims)
    errs = []
    if missing:
        errs.append(f"「## {title}」里缺这些维度：" + "、".join(missing) + "（每维一行 `- <编号> <0–3> 证据：…`）")
    for d, v in got.items():
        s, ev = v["score"], v["evidence"]
        if s not in (0, 1, 2, 3):
            errs.append(f"{d} 分数 {s} 不在 0–3")
        elif s >= 2 and len(ev) < 8:
            errs.append(f"{d} 打了 {s} 分但没有证据（至少 8 个字，指到镜头、秒数、图上位置、文件行或数字）")
        elif s == 1 and rows == 0:
            errs.append(f"{d} 打 1 分（有问题），问题表里必须有对应条目")
        elif s == 0 and len(ev) < 2:
            errs.append(f"{d} 打 0 分（没查 / 查不了）要写原因")
    if errs:
        raise SystemExit("打勾被拒：\n  " + "\n  ".join(errs))
    return got


def tick_slot(a: argparse.Namespace, run: Path, data: dict, it: dict) -> int:
    """独立审稿人提交本人报告。"""
    slot = a.slot or "a"
    if slot != "a":
        raise SystemExit("仅支持当前单审位 a")
    s = it["slots"][slot]
    if s.get("status") == "done":
        raise SystemExit("已完成报告不能重新打勾或改写来源；请开新轮")
    by = a.by.strip()
    check_identity(by, data, f"{it['id']}__{slot}")
    if by != f"{s['model']}/{it['id']}__{slot}":
        raise SystemExit("打勾被拒：署名与当前派单的审稿人不一致。")
    rp = resolve(a.report)
    if not rp.is_file() or not rp.read_text(encoding="utf-8").strip():
        raise SystemExit(f"打勾被拒：报告不存在或是空的：{rp}")
    text = rp.read_text(encoding="utf-8")
    counts, rows, clean = parse_report(text)
    if rows == 0 and not clean:
        raise SystemExit("打勾被拒：报告里没有含「严重度」列的问题表，也没有写「结论：无问题」。按审稿说明的格式改好再打勾。")
    scores = validate_scores(text, [r["id"] for r in it["rubric"]], rows)
    for key, value in scores.items():
        if key.startswith("IMG") and value["score"] >= 2 and value["evidence"].startswith(("待复核", "阻断")):
            raise SystemExit(f"打勾被拒：{key} 仍需复核或阻断，不能同时给通过分。")
    r_check = None
    if data.get("loop", 1) > 1:
        got, _ = parse_scores(section(text, "评分表"), ["R"])
        if "R" in got:
            r_check = "✓" if got["R"]["score"] >= 2 else "✗"
            if got["R"]["score"] >= 2 and len(got["R"]["evidence"]) < 8:
                raise SystemExit("打勾被拒：R（复核上一轮）打了高分但没有证据。")
        else:
            m, _ = parse_must(text, [{"id": "R", "text": ""}])
            r_check = m.get("R")
        if not r_check:
            raise SystemExit("打勾被拒：复核轮要在「## 评分表」（或「## 必查项」）写一行 R：逐条复核 previous.md 里的问题。")
    stale = stale_files(data)
    if stale:
        raise SystemExit("打勾被拒：审查开始后被审材料变了，这张审查单已作废，请重开：\n  " + "\n  ".join(stale[:10]))
    dst = run / s["report"]
    if rp != dst.resolve():
        dst.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(rp, dst)
    s.update(status="done", ticked_at=now(), by=by, scores=scores, findings=counts, rows=rows, clean=clean,
             finding_rows=parse_rows(text), report_sha=sha(dst), **({"r_check": r_check} if r_check else {}))
    s.pop("note", None)
    if a.note:
        s["note"] = a.note
    data["log"].append({"at": now(), "item": it["id"], "slot": slot, "event": "tick", "by": by,
                        **({"note": a.note} if a.note else {})})
    it["ticked_by_list"] = [x["by"] for x in it["slots"].values() if x.get("status") == "done"]
    it["ticked_by"] = " + ".join(it["ticked_by_list"])
    it["ticked_at"] = now()
    reconcile(run, data, it)
    data["state"] = state_of(data, [])
    save(run, data)
    low = [f"{d} {v['score']}" for d, v in scores.items() if v["score"] <= 1]
    print(f"已打勾：{it['id']}__{slot}（{rows} 条问题；低分维度：{'、'.join(low) or '无'}）。该项状态：{it['status']}"
          + f"。进度 {sum(x['status'] == 'done' for x in data['items'])}/{len(data['items'])}，审查单状态：{data['state']}")
    return 0


def union_rows(groups: list[tuple[str, list[dict]]]) -> list[dict]:
    out, seen = [], {}
    for src, rows in groups:
        for r in rows:
            key = tuple(re.sub(r"\s+", "", c) for c in r["cells"])
            if key in seen:
                if src not in seen[key]["from"]:
                    seen[key]["from"].append(src)
                continue
            row = {**r, "from": [src]}
            seen[key] = row; out.append(row)
    return out


def reconcile(run: Path, data: dict, it: dict) -> None:
    a = it["slots"]["a"]
    it["scores"] = {r["id"]: {"name": r["name"], "a": a["scores"][r["id"]]["score"], "a_ev": a["scores"][r["id"]]["evidence"],
                              "b": None, "b_ev": "", "verdict": "单审", "agreed": a["scores"][r["id"]]["score"], "final": None}
                    for r in it["rubric"]}
    it["disputes"], it["audits"], it["reconciled_at"] = [], [], now()
    it["finding_rows"] = union_rows([("a", a.get("finding_rows", []))])
    recount(it)
    it.pop("judge", None)
    finalize(it)
    data["log"].append({"at": now(), "item": it["id"], "event": "reconcile", "note": "单审（只有 a 位）→ 完成"})
    write_reconcile(run, it)


def recount(it: dict) -> None:
    rows = it.get("finding_rows", [])
    it["findings"] = {s: sum(r["sev"] == s for r in rows) for s in SEVERITIES}
    it["rows"] = len(rows)
    it["clean"] = not rows


def finalize(it: dict) -> None:
    for v in it["scores"].values():
        v["final"] = v["agreed"]
    it["final_scores"] = {d: v["final"] for d, v in it["scores"].items()}
    it["must_result"] = {d: ("✓" if f >= 2 else "✗") for d, f in it["final_scores"].items()}
    rc = [x.get("r_check") for x in it["slots"].values() if x.get("r_check")]
    if rc:
        it["must_result"]["R"] = "✗" if "✗" in rc else "✓"
    it["status"] = "done"
    it["done_at"] = now()


def write_reconcile(run: Path, it: dict) -> None:
    cell = lambda s: str(s).replace("|", "/").replace("\n", " ")
    a = it["slots"]["a"]
    lines = [f"# {it['id']}（{it['law_name']}）单审", "", f"- 审稿人：{a.get('by')}（{a['model']}）报告 `{a['report']}`", "- 状态：完成", "",
             "## 评分", "", "| 维度 | 分 | 证据 |", "|---|---|---|"]
    lines += [f"| {d} {cell(v['name'])} | {v['a']} | {cell(v['a_ev'])} |" for d, v in it["scores"].items()]
    lines += ["", "## 问题表", ""]
    if it.get("finding_rows"):
        lines += ["| 镜头 | 原条秒数 | 法则·子类 | 严重度 | 本该哪关抓到 | 证据 | 建议改动 |", "|---|---|---|---|---|---|---|"]
        lines += [f"| {cell(r['shot'])} | {cell(r['sec'])} | {cell(r['sub'])} | {cell(r['sev'])} | {cell(r['gate'])} | {cell(r['evidence'])} | {cell(r['fix'])} |"
                  for r in sorted(it["finding_rows"], key=lambda r: SEVERITIES.index(r["sev"]) if r["sev"] in SEVERITIES else 9)]
    else:
        lines.append("结论：无问题")
    (run / "reconcile").mkdir(exist_ok=True)
    (run / it["report"]).write_text("\n".join(lines) + "\n", encoding="utf-8")


def cmd_fail(a: argparse.Namespace) -> int:
    run = resolve(a.run); data = load(run)
    it = next((x for x in data["items"] if x["id"] == a.item), None)
    if not it:
        raise SystemExit(f"审查单里没有审稿人 {a.item}")
    slot = a.slot or "a"
    if data.get("state") in CLOSED or it["slots"][slot].get("status") == "done":
        raise SystemExit("已完成的审稿不能改写，重审请另开轮次")
    it["slots"][slot].update(status="failed", note=a.note, failed_at=now())
    it["status"] = "failed"
    data["log"].append({"at": now(), "item": it["id"], "event": "fail", "note": a.note, **({"slot": slot} if slot else {})})
    data["state"] = state_of(data, []); save(run, data)
    print(f"已记失败：{it['id']}{'__' + slot if slot else ''}。失败的不算审完，需重派后由审稿人打勾。")
    return 0


def cmd_dispatch(a: argparse.Namespace) -> int:
    """登记派单（follow-up 036，用户 2026-11-08：审查单要能看到每一步由哪个独立 agent 审、用的什么指令、什么 skill）。
    每派一次记一条：执行方式（Kimi 子代理 / kimi -p …）、模型、完整指令原文（另存 agents/<代号>_<n>.md）、依据的规则与技能、
    之后用 --reply-file 补登它最后的回复。只是元数据，不改被审材料，收轮后也能补登。"""
    run = resolve(a.run); data = load(run)
    it = next((x for x in data["items"] if x["id"] == a.item), None)
    if not it:
        raise SystemExit(f"审查单里没有审稿人 {a.item}")
    slot = a.slot or "a"
    holder = it["slots"][slot]
    task = holder["prompt"]
    agents = holder.setdefault("agents", [])
    if a.reply_file and not a.prompt_file:          # 只补登回复：挂到最近一次派单上
        if not agents:
            raise SystemExit("还没有派单记录，先登记派单再补回复")
        agents[-1]["reply"] = Path(a.reply_file).read_text(encoding="utf-8").strip()
        agents[-1]["replied_at"] = now()
        mirror = next((x for x in reversed(it.get("agents", [])) if slot and x.get("slot") == slot and x.get("n") == agents[-1]["n"]), None)
        if mirror is not None and mirror is not agents[-1]:
            mirror.update(reply=agents[-1]["reply"], replied_at=agents[-1]["replied_at"])
        save(run, data)
        print(f"已补登回复：{it['id']}{'__' + slot if slot else ''} 第 {len(agents)} 次派单"); return 0
    if not a.prompt_file:
        raise SystemExit("登记派单要给 --prompt-file（发给审稿人的完整指令原文）")
    import review_runtime
    if holder.get("status") == "done":
        raise SystemExit("已完成的审稿位不能重派或改写实际来源；重审请开新轮")
    selected = review_runtime.resolve(a.runner)
    a.runner = selected
    if a.model in ("auto", ""):
        a.model = selected
    if (holder.get("runner"), holder.get("model")) != (selected, a.model):
        holder.setdefault("runtime_history", []).append({"at": now(), "runner": holder.get("runner"),
            "model": holder.get("model"), "status": holder.get("status"), "note": holder.get("note", "")})
        holder.update(runner=selected, model=a.model)
        data["log"].append({"at": now(), "item": it["id"], "slot": slot, "event": "select-runner",
                            "by": selected, "note": "按当前会话/显式选择切换未完成单审位；保留原派单和失败历史"})
        if data.get("kind") == "edu_lines":
            import edu_review
            edu_review.refresh_runtime_prompt(run, it["id"], slot, a.model)
        else:
            (run / holder["prompt"]).write_text(slot_prompt(it, slot, run, data["stage_name"],
                data.get("scoring") or DEFAULT_SCORING, data.get("loop", 1)), encoding="utf-8")
    n = len(agents) + 1
    rel_prompt = f"agents/{it['id']}{'__' + slot if slot else ''}_{n}.md"
    (run / "agents").mkdir(exist_ok=True)
    (run / rel_prompt).write_text(Path(a.prompt_file).read_text(encoding="utf-8"), encoding="utf-8")
    law = it.get("law", "")
    skills = [s.strip() for s in (a.skills or "").split(";") if s.strip()] or [
        f"审稿人名册 .agents/references/project/review_roster.json · 法则 {law}（{it.get('law_name', '')}）",
        "审稿说明 BRIEF.md（材料、规则、报告格式）", f"任务书 {task}（范围、要查什么、怎么查、评分维度 / 必查项、打勾命令）"]
    rec = {"n": n, "at": a.at or now(), "runner": a.runner, "model": a.model, "context": a.context or "全新上下文，看不到作者会话与别的审稿报告",
           "prompt": rel_prompt, "skills": skills, **({"slot": slot} if slot else {})}
    if a.reply_file:
        rec["reply"] = Path(a.reply_file).read_text(encoding="utf-8").strip(); rec["replied_at"] = now()
    if a.note:
        rec["note"] = a.note
    agents.append(rec)
    if slot:
        it.setdefault("agents", []).append(dict(rec))
    data["log"].append({"at": now(), "item": it["id"], "event": "dispatch", "by": a.runner, "note": f"{a.model} · 第 {n} 次派单",
                        **({"slot": slot} if slot else {})})
    save(run, data)
    print(f"已登记派单：{it['id']}{'__' + slot if slot else ''} 第 {n} 次 · {a.runner} · {a.model} · 指令 {rel_prompt}")
    return 0


def state_of(data: dict, stale: list[str]) -> str:
    if data.get("state") in CLOSED and not stale:
        return data["state"]
    if stale:
        return "已作废"
    return "已完成" if all(x["status"] == "done" for x in data["items"]) else "进行中"


def show(run: Path, data: dict, stale: list[str]) -> None:
    done = sum(x["status"] == "done" for x in data["items"])
    print(f"{data['title']}  [{data['state']}]  第 {data.get('loop', 1)}/{data.get('max_loops', 2)} 轮  {done}/{len(data['items'])}  （{rel(run)}）")
    mark = {"done": "x", "failed": "!", "pending": " ", "adjudicating": "~"}
    for x in data["items"]:
        f = x.get("findings") or {}
        if "slots" in x:
            ticks = "  ".join(f"{k}{'✓' if s.get('status') == 'done' else '!' if s.get('status') == 'failed' else '○'} {s['model']}"
                              + ("（代登记）" if s.get("attested") else "") for k, s in x["slots"].items())
            j = x.get("judge")
            jtxt = (f"  裁决{'✓' if j.get('status') == 'done' else '!' if j.get('status') == 'failed' else '○'} {j['model']}" if j else "")
            sev = ("  " + "，".join(f"{k}{v}" for k, v in f.items() if v)) if x.get("scores") else ""
            print(f"  [{mark.get(x['status'], ' ')}] {x['id']:<14} {x['law_name']:<8} 范围：{'、'.join(x['scope'])}  {ticks}{jtxt}{sev}")
            if x.get("scores"):
                print("        " + "  ".join(f"{d} {v['a']}/{v['b']}→{'?' if v['final'] is None else v['final']}"
                                            + ("（分歧）" if v["verdict"] == "分歧" else "（抽查）" if v["verdict"] == "抽查" else "")
                                            for d, v in x["scores"].items()))
            for k, s in x["slots"].items():
                if s.get("status") == "failed":
                    print(f"        {k} 位失败：{s.get('note', '')}")
            continue
        extra = ("  " + "，".join(f"{k}{v}" for k, v in f.items() if v)) if x["status"] == "done" else (f"  失败：{x.get('note', '')}" if x["status"] == "failed" else "")
        print(f"  [{mark.get(x['status'], ' ')}] {x['id']:<14} {x['law_name']:<8} 范围：{'、'.join(x['scope'])}{extra}")
    if (run / ISSUES_JSON).is_file():
        iss = load_issues(run)
        open_ = [i for i in iss if not resolved(i)]
        print(f"  问题清单 {len(iss)} 条（" + "，".join(f"{LEVEL_NAME[l]} {sum(i['level'] == l for i in iss)}" for l in LEVELS) +
              f"）；未处理 {len(open_)}，其中严重 {sum(i['level'] == 'critical' for i in open_)}")
    if stale:
        print("  材料已变（审查单作废）：" + "、".join(stale[:6]) + ("…" if len(stale) > 6 else ""))


def cmd_status(a: argparse.Namespace, gate: bool = False) -> int:
    run = resolve(a.run); data = load(run)
    if not current_review(data):
        print("历史审查单（只读）", rel(run), data.get("state", ""))
        return int(gate)
    stale = stale_files(data)
    st = state_of(data, stale)
    if st != data.get("state"):
        data["state"] = st; save(run, data)
    show(run, data, stale)
    if gate:
        if st in CLOSED or st == "已完成":
            if broken := report_errors(run, data):
                print("审稿证据缺失或已变：" + "、".join(broken))
                return 1
        if st in CLOSED:
            crit = [i for i in load_issues(run) if i["level"] == "critical" and not resolved(i)]
            if crit:
                print(f"未处理的严重（critical）问题 {len(crit)} 个：")
                for i in crit:
                    print(f"  {i['id']} [{i['status']}] {i['category']} {i['dimension']} {'、'.join(i['shots'])}：{i['problem'][:60]}")
                print("审查闸门未通过，请先处理严重问题。")
                return 1
            if not is_file(run / ISSUES_JSON) or (data.get("verdict") or {}).get("result") != "可出片":
                print("审查闸门未通过，收轮结论尚未通过。")
                return 1
        if st in {"已完成"} | CLOSED:
            print("审查闸门：通过（独立单审已完成，材料未变）"); return 0
        waiting = "还有没打勾的审稿人"
        print("审查闸门：不通过（" + ("材料已变，重开审查单" if stale else waiting) + "）"); return 1
    return 0


def chain_runs(data: dict, root: Path) -> list[tuple[Path, dict]]:
    out = []
    for p in sorted(root.glob(f"*/{CHECKLIST}")):
        d = json.loads(p.read_text(encoding="utf-8"))
        if d.get("chain", d["id"]) == data.get("chain", data["id"]):
            out.append((p.parent, d))
    return sorted(out, key=lambda x: x[1].get("loop", 1))


def verdict_from_text(text: str) -> dict:
    t = (text or "").strip()
    res = "不可出片" if re.search(r"不可出片|不建议|不能出片|暂不|先修", t) else "可出片" if ("可出片" in t or "可以出片" in t) else ""
    return {"result": res, "text": t, "reasons": []}


def auto_verdict(run: Path, data: dict, issues: list[dict] | None) -> dict:
    """未解决的严重问题阻止出片。"""
    if issues is None:
        issues = derive_issues(run, data) if all(x.get("status") == "done" for x in data["items"]) else []
        for i in issues:
            i.setdefault("status", "open")
    crit = [i for i in issues if i["level"] == "critical" and not resolved(i)]
    if crit:
        reasons = [f"{(i.get('id') + ' ') if i.get('id') else ''}{i['category']}·{i['dimension']} {'、'.join(i['shots'])}：{i['problem'][:60]}"
                   for i in crit[:12]] + ([f"……另有 {len(crit) - 12} 个"] if len(crit) > 12 else [])
        return {"result": "不可出片", "text": f"还有 {len(crit)} 个严重问题没处理", "reasons": reasons}
    return {"result": "可出片", "text": "没有未处理的严重问题", "reasons": []}


def accept_fixes(run: Path, data: dict, stale: list[str]) -> None:
    """最后一轮修复落地后，材料必然变了，按修复后的材料收轮（follow-up 069）：只限最后一轮、全部打勾、严重与主要问题都已登记处理。
    记下被审版本的指纹和修复改动的文件；这些修复没有再经独立审稿，由用户出片前在对话里审（提交前会复核材料）。"""
    loop, top = int(data.get("loop", 1)), int(data.get("max_loops", 2))
    if loop < top:
        raise SystemExit(f"--accept-fixes 只用于最后一轮（第 {top} 轮），现在是第 {loop} 轮：修复后开下一轮复审。")
    if not all(x["status"] == "done" for x in data["items"]):
        raise SystemExit("还不能收轮：要全部打勾。")
    issues = write_issues(run, data)
    open_ = [i["id"] for i in issues if i["level"] in ("critical", "major") and not resolved(i)]
    if open_:
        raise SystemExit("严重 / 主要问题还没登记处理（review_run.py fix）：" + "、".join(open_))
    if data.get("state") == "已收轮":                       # 收轮后、用户确认前又补了修复：重新收轮，被审版本仍是最初那份
        data["state"] = "已完成"
    ep = REPO / data["target"]
    data.setdefault("reviewed_materials", data.get("materials", {}))
    stale = sorted(set(stale) | set((data.get("accepted_fixes") or {}).get("changed", [])))
    data["materials"] = fingerprint(ep, data["stage"], layout(ep, data["scenes"]), data["scenes"])
    data["accepted_fixes"] = {"at": now(), "changed": stale}
    data["log"].append({"at": now(), "event": "accept_fixes", "note": f"按修复后材料收轮，修复改了 {len(stale)} 个文件，未经独立复审"})


def cmd_conclude(a: argparse.Namespace) -> int:
    run = resolve(a.run); data = load(run)
    stale = stale_files(data)
    if getattr(a, "accept_fixes", False) and stale:
        accept_fixes(run, data, stale)
        stale = []
    if state_of(data, stale) != "已完成":
        raise SystemExit("还不能收轮：要全部打勾且材料未变。")
    if broken := report_errors(run, data):
        raise SystemExit("审稿证据缺失或已变：" + "、".join(broken))
    rounds = chain_runs(data, run.parent)
    issues = write_issues(run, data)
    verdict = auto_verdict(run, data, issues)
    if a.verdict.strip():
        given = verdict_from_text(a.verdict)
        if verdict["result"] != "可出片" and given["result"] == "可出片":
            raise SystemExit("存在未解决的严重问题，不能手写可出片结论。")
        verdict = {"result": given["result"] or verdict["result"], "text": given["text"], "reasons": verdict["reasons"]}
    head = f"- 结论：{verdict['result']}" + (f"：{verdict['text']}" if verdict["text"] and verdict["text"] != verdict["result"] else "")
    lines = [f"# 审查结果：{data['title']}", "",
             f"- 集：{data['target']}；阶段：{data['stage_name']}；共 {len(rounds)} 轮（上限 {data.get('max_loops', 2)}）；最后一轮：`{rel(run)}`",
             head, *[f"  - {r}" for r in verdict["reasons"]],
             "- 本轮结论仅记录独立审查结果。视频生成另由用户在本批清单上点击，或在当前对话明确下令「出片」。",
             "", "## 各轮", "", "| 轮 | 审查单 | 审稿人 | 重出 | 可剪 | 记录 | 存疑 | 这轮之前改了什么 |", "|---|---|---|---|---|---|---|---|"]
    for p, d in rounds:
        t = {s: sum((x.get("findings") or {}).get(s, 0) for x in d["items"]) for s in SEVERITIES}
        ch = (d.get("changes") or "").strip().splitlines()
        lines.append(f"| {d.get('loop', 1)} | `{p.name}` | {len(d['items'])} | {t['重出']} | {t['可剪']} | {t['记录']} | {t['存疑']} | {(ch[0][:60] + '…') if ch else '—'} |")
    lines += ["", *score_summary(data), "", "## 问题清单（由评分与问题表推出，详见 issues.md）", "",
              "| 级别 | 总数 | 未处理 |", "|---|---|---|",
              *[f"| {LEVEL_NAME[l]}（{l}） | {sum(i['level'] == l for i in issues)} | {sum(i['level'] == l and not resolved(i) for i in issues)} |" for l in LEVELS],
              "", "## 最后一轮仍未解决的问题", ""]
    rest = [i for i in issues if not resolved(i) and i["level"] != "minor"]
    lines += issue_table(rest) if rest else ["（无）"]
    if data.get("accepted_fixes"):
        ch = data["accepted_fixes"]["changed"]
        lines += ["", "## 最后一轮修复（未经独立复审）", "",
                  f"最后一轮审完后按问题清单修复，改了 {len(ch)} 个被审文件；按修复后的材料收轮（--accept-fixes）。"
                  "这些修复没有再经独立审稿，出片前由用户在对话里审；之后材料再变，必须重新核验。", "",
                  *[f"- `{c}`" for c in ch[:40]], *([f"- …共 {len(ch)} 个"] if len(ch) > 40 else [])]
    if a.note:
        lines += ["", "## 作者说明", a.note]
    (run / RESULT).write_text("\n".join(lines) + "\n", encoding="utf-8")
    data["state"] = "已收轮"; data["concluded_at"] = now(); data["result"] = RESULT; data["verdict"] = verdict
    data["log"].append({"at": now(), "event": "conclude", "note": f"{verdict['result']}：{verdict['text']}"})
    save(run, data)
    print(f"已收轮：{rel(run / RESULT)}；结论：{verdict['result']}（{verdict['text']}）。"
          + ("视频生成须另行核验本批清单与授权。" if verdict["result"] == "可出片" else ""))
    return 0


# ---------------------------------------------------------------- 评分汇总、问题清单、方案
ISSUES_JSON = "issues.json"
ISSUES_MD = "issues.md"


def score_summary(data: dict) -> list[str]:
    """每类按审稿维度列实际分数，跨范围取最低分。"""
    out = ["## 评分汇总", "", "| 类别 | 维度 | 分数 |", "|---|---|---|"]
    scores = {}
    for it in data["items"]:
        for dim, result in it.get("scores", {}).items():
            key = (it["law_name"], dim, result["name"])
            scores.setdefault(key, []).append(result["final"])
    for (law, dim, name), values in scores.items():
        out.append(f"| {law} | {dim} {name} | {min(values)} |")
    return out


def load_issues(run: Path) -> list[dict]:
    p = run / ISSUES_JSON
    return json.loads(read_text(p)).get("issues", []) if is_file(p) else []


def resolved(i: dict) -> bool:
    return i.get("status") == "implemented" or (i.get("status") == "wontfix" and bool((i.get("reason") or "").strip()))


def _norm(s: str) -> str:
    return re.sub(r"[\s`*_]", "", s or "").lower()


def _uniq(xs) -> list:
    out = []
    for x in xs:
        if x and x not in out:
            out.append(x)
    return out


def cost_of(fixes: list[str]) -> str:
    text = " ".join(fixes)
    return "要积分" if "要积分" in text else "便宜" if "便宜" in text else ""


def dims_in(text: str, rubric: list[dict]) -> list[str]:
    return [r["id"] for r in rubric if re.search(rf"(?<![A-Za-z0-9]){re.escape(r['id'])}(?![A-Za-z0-9])", text or "")
            or (len(r.get("name", "")) >= 2 and r["name"] in (text or ""))]


def derive_issues(run: Path, data: dict) -> list[dict]:
    """问题清单：最终分 ≤1 的维度各成一条（带独立审稿人的证据与对应问题行）；问题表里其余的行按「镜头＋法则·子类」去重各成一条。
    级别：critical＝某维 0 分、任一重出行、或名册标 critical 的维度 ≤1；major＝其余 1 分维度与可剪行；minor＝记录；verify＝存疑。"""
    out, by_key = [], {}
    for it in data["items"]:
        if it.get("status") != "done":
            continue
        rubric = it.get("rubric") or []
        if "slots" in it:
            names = {k: s.get("by") or f"{it['id']}__{k}" for k, s in it["slots"].items()}
            if (it.get("judge") or {}).get("by"):
                names["judge"] = it["judge"]["by"]
            rows = it.get("finding_rows", [])
        else:
            names = {"v2": it.get("ticked_by") or it["id"]}
            rp = run / it["report"]
            rows = [{**r, "from": ["v2"]} for r in parse_rows(read_text(rp))] if is_file(rp) else []
        used: set[int] = set()
        crit = {r["id"] for r in rubric if r.get("critical")}
        q = {r["id"]: r.get("question", "") for r in rubric}
        for d, v in (it.get("scores") or {}).items():
            f = v.get("final")
            if f is None or f > 1:
                continue
            match = [k for k, r in enumerate(rows) if d in dims_in(r["sub"], rubric)] or \
                    [k for k, r in enumerate(rows) if re.search(rf"(?<![A-Za-z0-9]){re.escape(d)}(?![A-Za-z0-9])", r["raw"])]
            used |= set(match)
            mrows = [rows[k] for k in match]
            level = "critical" if f == 0 or d in crit or any(r["sev"] == "重出" for r in mrows) else "major"
            ev = [f"a（{v['a']} 分）：{v['a_ev']}"] + ([f"b（{v['b']} 分）：{v['b_ev']}"] if v.get("b") is not None else [])
            ev += [f"裁决（{f} 分）：{v['judge_reason']}"] if v.get("judge_reason") else []
            ev += [r["evidence"] for r in mrows if r["evidence"]]
            fixes = _uniq(r["fix"] for r in mrows)
            out.append({"key": f"dim:{it['id']}:{d}", "level": level, "law": it["law"], "category": it["law_name"], "item": it["id"],
                        "dimension": f"{d} {v['name']}", "shots": _uniq(r["shot"] for r in mrows),
                        "problem": f"{d} {v['name']} 最终 {f} 分：{q.get(d, '')}" + (f"；{mrows[0]['evidence']}" if mrows and mrows[0]["evidence"] else ""),
                        "evidence": ev, "sources": _uniq([names.get("a"), names.get("b"), names.get("judge") if v.get("judge_reason") else None]
                                                         + [names.get(s) for r in mrows for s in r["from"]]),
                        "fix": "；".join(fixes), "cost": cost_of(fixes), "scores": {"a": v["a"], "b": v["b"], "final": f},
                        "rows": [r["raw"] for r in mrows]})
        for k, r in enumerate(rows):
            if k in used:
                continue
            level = SEV_LEVEL.get(r["sev"], "verify")
            key = f"row:{it['law']}:{_norm(r['shot'])}:{_norm(r['sub'])}"
            src = [names.get(s, s) for s in r["from"]]
            if key in by_key:
                i = by_key[key]
                if LEVELS.index(level) < LEVELS.index(i["level"]):
                    i["level"] = level
                i["evidence"] = _uniq(i["evidence"] + [r["evidence"]])
                i["sources"] = _uniq(i["sources"] + src)
                fixes = _uniq(i["fix"].split("；") + [r["fix"]])
                i.update(fix="；".join(fixes), cost=cost_of(fixes))
                i["rows"].append(r["raw"])
                continue
            i = {"key": key, "level": level, "law": it["law"], "category": it["law_name"], "item": it["id"], "dimension": r["sub"],
                 "shots": _uniq([r["shot"]]), "problem": f"{r['sub']}：{r['evidence']}" if r["sub"] else r["evidence"],
                 "evidence": _uniq([r["evidence"]]), "sources": _uniq(src), "fix": r["fix"], "cost": cost_of([r["fix"]]),
                 "severity": r["sev"], "rows": [r["raw"]]}
            by_key[key] = i; out.append(i)
    order = {x["id"]: n for n, x in enumerate(data["items"])}
    return sorted(out, key=lambda i: (LEVELS.index(i["level"]), order.get(i["item"], 99)))


def write_issues(run: Path, data: dict) -> list[dict]:
    """推导问题清单并与已有 issues.json 合并（按 key 保留编号、方案、状态）；写 issues.json 与 issues.md。"""
    old = {i["key"]: i for i in load_issues(run)}
    n = max([int(i["id"][1:]) for i in old.values() if re.fullmatch(r"I\d+", i.get("id", ""))] or [0])
    issues = []
    for i in derive_issues(run, data):
        prev = old.get(i["key"])
        if prev:
            i.update(id=prev["id"], status=prev.get("status", "open"), solution=prev.get("solution", ""),
                     reason=prev.get("reason", ""), history=prev.get("history", []))
            i.update({k: prev[k] for k in ("files", "frames", "solution_source") if prev.get(k)})      # fix --file / --before --after 登记的
        else:
            n += 1
            i.update(id=f"I{n}", status="open", solution="", reason="", history=[])
        issues.append(i)
    write_text(run / ISSUES_JSON, json.dumps({"run": data["id"], "generated_at": now(), "issues": issues}, ensure_ascii=False, indent=1))
    write_text(run / ISSUES_MD, issues_md(data, issues))
    return issues


def _c(s) -> str:
    return str(s or "").replace("|", "/").replace("\n", " ")


def issue_table(issues: list[dict]) -> list[str]:
    lines = ["| 问题 | 级别 | 类别·维度 | 镜头 | 问题 | 来源 | 建议改动 | 成本 | 状态 | 方案 |", "|---|---|---|---|---|---|---|---|---|---|"]
    for i in issues:
        lines.append(f"| {i['id']} | {LEVEL_NAME[i['level']]} | {_c(i['category'])}·{_c(i['dimension'])} | {_c('、'.join(i['shots']))} | "
                     f"{_c(i['problem'][:120])} | {_c('、'.join(i['sources']))} | {_c(i['fix'])} | {i['cost'] or '—'} | {i['status']} | "
                     f"{_c(i.get('solution'))}{'（理由：' + _c(i['reason']) + '）' if i.get('reason') else ''} |")
    return lines


def issues_md(data: dict, issues: list[dict]) -> str:
    lines = [f"# 问题清单：{data['title']}", "",
             "由单审评分（最终分 ≤1 的维度）与问题表推出。严重＝某维 0 分、任一「重出」、或关键维度 ≤1；主要＝其余 1 分维度与「可剪」；"
             "待核实＝「存疑」；记录＝「记录」。每条用 `review_run.py fix <审查单> <I编号> --solution \"…\" --status planned|implemented|wontfix` 记方案；"
             "严重与主要都 implemented（或 wontfix 写理由）后才能开下一轮。", "",
             "| 级别 | 条数 | 未处理 |", "|---|---|---|",
             *[f"| {LEVEL_NAME[l]}（{l}） | {sum(i['level'] == l for i in issues)} | {sum(i['level'] == l and not resolved(i) for i in issues)} |" for l in LEVELS],
             "", *(issue_table(issues) if issues else ["（没有问题）"]), "", "## 证据", ""]
    for i in issues:
        lines += [f"### {i['id']} {LEVEL_NAME[i['level']]} · {i['category']} · {i['dimension']}", *[f"- {e}" for e in i["evidence"] if e]]
        if i.get("scores"):
            lines.append(f"- 分数：a {i['scores']['a']} / b {i['scores']['b']} → 最终 {i['scores']['final']}")
        lines += [*[f"  {r}" for r in i["rows"]], ""]
    return "\n".join(lines) + "\n"


def changes_from_issues(issues: list[dict], user: str) -> str:
    done = [i for i in issues if i.get("solution") or i.get("status") != "open"]
    lines = ["## 按问题清单的方案（review_run.py fix 登记）", ""]
    lines += ([f"- {i['id']} [{LEVEL_NAME[i['level']]}·{i['status']}] {i['category']}·{i['dimension']} {'、'.join(i['shots'])}：{i.get('solution') or '—'}"
               + (f"（理由：{i['reason']}）" if i.get("reason") else "") for i in done] or ["（无）"])
    if user.strip():
        lines += ["", "## 补充说明", user.strip()]
    return "\n".join(lines)


def previous_from_issues(prev_run: Path, prev: dict, issues: list[dict]) -> str:
    out = [f"# 上一轮（第 {prev.get('loop', 1)} 轮）的问题清单", "", f"审查单：`{prev_run}`（详见其 issues.md）", "",
           "本轮每位审稿人在「## 评分表」的 R 一行逐条复核**本类别**的问题：是否已按「方案」改好、有没有带出新问题；没改好的写进问题表。", ""]
    by_law: dict[str, list[dict]] = {}
    for i in issues:
        by_law.setdefault(i["category"], []).append(i)
    for cat, xs in by_law.items():
        out += [f"## {cat}", "", *issue_table(xs), ""]
    if not issues:
        out.append("（上一轮没有问题）")
    return "\n".join(out)


def cmd_issues(a: argparse.Namespace) -> int:
    run = resolve(a.run); data = load(run)
    if any(x.get("status") != "done" for x in data["items"]):
        raise SystemExit("还没审完（有审稿项未打勾），推不出完整的问题清单。")
    issues = write_issues(run, data)
    print(f"问题清单：{rel(run / ISSUES_MD)}（" + "，".join(f"{LEVEL_NAME[l]} {sum(i['level'] == l for i in issues)}" for l in LEVELS) + "）")
    for i in issues:
        print(f"  {i['id']:<4} {i['level']:<8} {i['status']:<11} {i['category']}·{i['dimension']} {'、'.join(i['shots'])} — {i['problem'][:60]}"
              + (f"  [{i['cost']}]" if i["cost"] else ""))
    return 0


def cmd_fix(a: argparse.Namespace) -> int:
    run = resolve(a.run); data = load(run)
    issues = load_issues(run) or (write_issues(run, data) if all(x.get("status") == "done" for x in data["items"]) else [])
    i = next((x for x in issues if x["id"] == a.issue), None)
    if not i:
        raise SystemExit(f"问题清单里没有 {a.issue}（先运行 issues）；有：{'、'.join(x['id'] for x in issues) or '无'}")
    if a.status not in FIX_STATUS[1:]:
        raise SystemExit("--status 只能是 planned / implemented / wontfix")
    if not a.solution.strip():
        raise SystemExit("--solution 要写准备怎么改 / 已经怎么改了（wontfix 写不改的处理方式）")
    if a.status == "wontfix" and not a.reason.strip():
        raise SystemExit("wontfix 必须用 --reason 写为什么不改（例如：要积分、收益小、交用户决定）")
    befores, afters = a.before or [], a.after or []
    if len(befores) != len(afters):
        raise SystemExit("--before 与 --after 要成对给（每张旧图对一张新图）")
    for f in befores + afters:
        if not resolve(f).is_file():
            raise SystemExit(f"图不存在：{f}")
    files = [rel(resolve(f)) for f in (a.file or [])]
    for f in files:
        if not (REPO / f).exists():
            print(f"注意：{f} 现在不存在（已删除或路径写错）")
    frames = [{"before": rel(resolve(b)), "after": rel(resolve(c))} for b, c in zip(befores, afters)]
    i.update(solution=a.solution.strip(), status=a.status, reason=a.reason.strip())
    if files:
        i["files"] = _uniq(i.get("files", []) + files)
    if frames:
        i["frames"] = i.get("frames", []) + [f for f in frames if f not in i.get("frames", [])]
    i.setdefault("history", []).append({"at": now(), "status": a.status, "solution": a.solution.strip(),
                                        **({"reason": a.reason.strip()} if a.reason else {}), **({"by": a.by.strip()} if a.by.strip() else {}),
                                        **({"files": files} if files else {}), **({"frames": frames} if frames else {})})
    (run / ISSUES_JSON).write_text(json.dumps({"run": data["id"], "generated_at": now(), "issues": issues}, ensure_ascii=False, indent=1), encoding="utf-8")
    (run / ISSUES_MD).write_text(issues_md(data, issues), encoding="utf-8")
    data["log"].append({"at": now(), "event": "fix", "item": i["item"], "note": f"{i['id']} → {a.status}：{a.solution.strip()[:80]}",
                        **({"by": a.by.strip()} if a.by.strip() else {})})
    save(run, data)
    left = [x for x in issues if x["level"] in ("critical", "major") and not resolved(x)]
    print(f"已登记：{i['id']} {a.status}" + (f"（文件 {len(files)} 个）" if files else "") + (f"（前后图 {len(frames)} 对）" if frames else "") +
          f"。严重 / 主要问题还剩 {len(left)} 个未处理" + ("；全部处理后可 new --after 开下一轮。" if left else "，可以 new --after 开下一轮。"))
    return 0


# ---------------------------------------------------------------- 修复页（用户 2026-11-08：审查结果链到修复页，两边关联）
CORR_JSON = "corrections.json"
CORR_MD = "corrections.md"
SPEC_FIELDS = (("duration", "时长"), ("cast", "出场"), ("action", "动作"), ("blocking", "走位"), ("beats", "节拍"), ("camera", "镜头"),
               ("lighting", "光线"), ("dialogue", "台词"), ("props", "道具"), ("extras", "路人"), ("point", "看点"))
SPEC_MD_KEYS = {"动作": "action", "走位": "blocking", "节拍": "beats", "镜头": "camera", "光线": "lighting", "台词": "dialogue"}
VERIFY = ("已复核通过", "复核仍有问题", "待复核")


def _val(v) -> str:
    if v is None:
        return ""
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    if isinstance(v, list):
        return ", ".join(_val(x) for x in v)
    if isinstance(v, dict):
        return json.dumps(v, ensure_ascii=False, sort_keys=True)
    t = str(v).strip()
    return "" if t in ("（无）", "None") else t


def parse_spec_md(text: str) -> dict[str, str]:
    """审查单 materials/shots/<productionKey>/spec.md（spec_lines 写的格式）→ 字段。只有这些字段：时长、出场、动作、走位、节拍、镜头、光线、台词。"""
    out: dict[str, str] = {}
    m = re.search(r"设计时长[:：]\s*([\d.]+)\s*秒", text)
    if m:
        out["duration"] = _val(float(m.group(1)))
    m = re.search(r"出场[:：]\s*([^；;\n]*)", text)
    if m:
        out["cast"] = ", ".join(x.strip() for x in m.group(1).split(",") if x.strip())
    body = text.split("## 分镜规格", 1)[1] if "## 分镜规格" in text else ""
    marks = list(re.finditer(r"^\*\*(动作|走位|节拍|镜头|光线|台词)\*\*[:：]", body, re.M))
    for k, mk in enumerate(marks):
        end = marks[k + 1].start() if k + 1 < len(marks) else len(body)
        chunk = body[mk.end():end]
        chunk = re.split(r"^##\s", chunk, maxsplit=1, flags=re.M)[0]
        out[SPEC_MD_KEYS[mk.group(1)]] = _val(chunk.strip())
    return out


def spec_fields(shot: dict) -> dict[str, str]:
    return {k: _val(shot.get(k)) for k, _ in SPEC_FIELDS if k in shot}


def spec_at(run: Path, sid: str, st: str) -> tuple[dict[str, str] | None, str]:
    """一张审查单审的那一版分镜：先看快照 filming_<场>.json，旧单退回 materials/shots/<productionKey>/spec.md。"""
    snap = run / SNAP / f"filming_{sid}.json"
    if is_file(snap):
        sc = json.loads(read_text(snap))
        shot = next((x for x in sc.get("shots", []) if x.get("id") == st), None)
        return (spec_fields(shot) if shot else None), rel(snap)
    md = run / "materials/shots" / f"{sid}_{st}" / "spec.md"
    if is_file(md):
        return parse_spec_md(read_text(md)), rel(md)
    return None, ""


def _pieces(text: str) -> list[str]:
    return [x.strip() for x in re.split(r"(?<=[。；！？;!?])|\n", text or "") if x and x.strip()]


def text_diff(a: str, b: str, pieces: bool = True) -> list[str]:
    import difflib
    sa, sb = (_pieces(a), _pieces(b)) if pieces else ((a or "").splitlines(), (b or "").splitlines())
    return list(difflib.unified_diff(sa, sb, lineterm="", n=1))[2:]


class Frames:
    """各镜首帧的所有版本：现行 planning/<镜>_first_frame.png ＋ planning/_*/ 下的归档（_r1、_r2、_r1b_old、_v2_old…）。sha 按需算、缓存。"""

    def __init__(self) -> None:
        self._sha: dict[tuple, str] = {}

    def sha(self, f: Path) -> str:
        st = f.stat(); key = (str(f), st.st_mtime_ns, st.st_size)
        if key not in self._sha:
            self._sha[key] = sha(f)
        return self._sha[key]

    def versions(self, ep: Path, sid: str, st: str) -> list[dict]:
        pl = ep / f"scenes/{sid}/shots/{st}/planning"
        files = [pl / f"{st}_first_frame.png"] + sorted(pl.glob(f"_*/{st}_first_frame.png"))
        return [{"file": f, "path": rel(f), "label": "现行" if f.parent == pl else f.parent.name,
                 "mtime": dt.datetime.fromtimestamp(f.stat().st_mtime)} for f in files if f.is_file()]

    def pick(self, vers: list[dict], want_sha: str = "", at: str = "") -> dict | None:
        """按 sha 找那一版；没有 sha 就取「那个时刻已经在的」最新一版（文件修改时间 ≤ 时刻）。"""
        if want_sha:
            return next((v for v in vers if self.sha(v["file"]) == want_sha), None)
        if at:
            t = dt.datetime.fromisoformat(at) + dt.timedelta(seconds=1)
            older = [v for v in vers if v["mtime"] <= t]
            return max(older, key=lambda v: v["mtime"]) if older else None
        return next((v for v in vers if v["label"] == "现行"), None)

    def out(self, v: dict | None, how: str) -> dict | None:
        if not v:
            return None
        return {"path": v["path"], "label": v["label"], "sha256": self.sha(v["file"]),
                "mtime": v["mtime"].isoformat(timespec="seconds"), "mtime_ms": int(v["file"].stat().st_mtime * 1000), "how": how}


def shot_keys(text: str, scenes: list[str]) -> list[str]:
    """问题里的镜头写法（s3_st3、s1_st3→s1_st5、「s1 全场（st3、st4、st5）」、单场单里的 st4）→ 场_镜 列表。"""
    out, cur = [], scenes[0] if len(scenes) == 1 else None
    for m in re.finditer(r"(?<![A-Za-z0-9_])((?:[a-zA-Z0-9_-]+_)?s\d+)(?:_((?:st|g)\d+))?(?![0-9])|(?<![A-Za-z0-9_])(st\d+)(?![0-9])", text or ""):
        if m.group(1):
            cur = m.group(1)
            if scenes and cur not in scenes:
                matches = [sid for sid in scenes if sid.endswith("_" + cur)]
                cur = matches[0] if len(matches) == 1 else None
            if cur and m.group(2):
                out.append(f"{cur}_{m.group(2)}")
        elif cur:
            out.append(f"{cur}_{m.group(3)}")
    return _uniq(out)


def find_child(run: Path, data: dict) -> tuple[Path, dict] | None:
    """下一轮：checklist 的 child，或同一 reviews 目录里 parent 指向本单的那张。"""
    if data.get("child") and (REPO / data["child"] / CHECKLIST).is_file():
        c = REPO / data["child"]
        return c, load(c)
    me = rel(run)
    for f in sorted(run.parent.glob(f"*/{CHECKLIST}")):
        d = json.loads(f.read_text(encoding="utf-8"))
        if d.get("parent") == me:
            return f.parent, d
    return None


def _bigrams(t: str) -> set[str]:
    t = _norm(t)
    return {t[k:k + 2] for k in range(len(t) - 1)}


def solutions_from_changes(issues: list[dict], changes: str, scenes: list[str]) -> int:
    """旧单（没有用 issues/fix 登记方案）：从下一轮 changes.md 的「- 法则 · 镜头 · 发现 → 处理」行配方案。同一法则同一镜头有多行时取和问题文字最像的一行。"""
    lines, law = [], ""
    for ln in changes.splitlines():
        h = re.match(r"^#{2,4}\s*([A-Za-z_]+)\s*$", ln.strip())
        if h:
            law = h.group(1); continue
        if ln.lstrip().startswith("- ") and "→" in ln:
            body = ln.strip()[2:]
            head = body.split("·", 1)[0].strip()
            lines.append({"law": head if re.fullmatch(r"[A-Za-z_]+", head) else law, "keys": shot_keys(body.split("→", 1)[0], scenes),
                          "left": body.split("→", 1)[0], "right": body.split("→", 1)[1].strip(), "text": body})
    n = 0
    for i in issues:
        keys = set(i.get("keys") or [])
        cands = [x for x in lines if x["law"] == i["law"] and keys & set(x["keys"])]
        if not cands:
            continue
        ref = _bigrams(i["problem"] + " ".join(i.get("evidence") or []))
        best = max(cands, key=lambda x: len(_bigrams(x["left"]) & ref))
        i.update(solution=best["right"], status="implemented", solution_source="changes.md", solution_line=best["text"])
        n += 1
    return n


def _subpart(s: str) -> str:
    """「连续性·站位（…）」→「站位（…）」：法则名本身不算子类，比子类要去掉。"""
    return s.split("·", 1)[1] if "·" in s else s


def same_sub(i: dict, dim: str, sub: str, r: dict, x: dict) -> bool:
    """下一轮问题表的一行和这条问题是不是同一个子类：维度编号相同、子类文字互相包含、行里写了这条的编号，或子类头一个词相同。"""
    if dim and dim in dims_in(r["sub"], x.get("rubric") or []):
        return True
    if i.get("id") and i.get("solution_source") != "changes.md" and re.search(rf"(?<![A-Za-z0-9]){re.escape(i['id'])}(?!\d)", r["raw"]):
        return True
    a, b = _norm(_subpart(i["dimension"])), _norm(_subpart(r["sub"]))
    if not a or not b:
        return False
    if a in b or b in a:
        return True
    ida, idb = re.match(r"[a-z]+\d+", a), re.match(r"[a-z]+\d+", b)
    if ida and idb:
        return ida.group(0) == idb.group(0)
    ha, hb = re.split(r"[·/（(、，,]", a)[0], re.split(r"[·/（(、，,]", b)[0]
    return len(ha) >= 2 and ha == hb


def verify_issue(i: dict, child: tuple[Path, dict] | None, cache: dict) -> dict:
    """下一轮有没有复核这条、结论如何：同一类审稿项的问题表里还有没有同镜头同子类的行、维度最终分、R 一行提到这条编号时怎么说。"""
    if not child:
        return {"status": "待复核", "how": ["还没开下一轮"]}
    cdir, cdata = child
    scenes = {k.rsplit("_", 1)[0] for k in i.get("keys") or []}
    items = [x for x in cdata["items"] if x.get("law") == i["law"] and (not scenes or not x.get("scope") or scenes & set(x["scope"]))]
    if not items:
        return {"status": "待复核", "run": rel(cdir), "how": [f"下一轮没有「{i['category']}」这一类审稿人"]}
    if any(x.get("status") != "done" for x in items):
        return {"status": "待复核", "run": rel(cdir), "how": ["下一轮这一类还没审完"]}
    how, still, rows_out = [], False, []
    keys = set(i.get("keys") or [])
    dim = i["dimension"].split()[0] if i["key"].startswith("dim:") else ""
    sub = _norm(i["dimension"])
    for x in items:
        if x["id"] not in cache:
            if "slots" in x:
                rows = x.get("finding_rows", [])
            else:
                rp = cdir / x["report"]
                rows = parse_rows(read_text(rp)) if is_file(rp) else []
            rtexts = []
            for who, rep in ([(k, cdir / sl["report"]) for k, sl in x["slots"].items()] if "slots" in x else [("", cdir / x["report"])]):
                if is_file(rep):
                    t = read_text(rep)
                    m = re.search(r"^\s*(?:[-*+]|\d+\.)?\s*[*_`]*R(?![A-Za-z0-9])[*_`]*.*$", section(t, "评分表") or section(t, "必查项"), re.M)
                    if m:
                        rtexts.append((who, m.group(0).strip()))
            cache[x["id"]] = (rows, rtexts)
        rows, rtexts = cache[x["id"]]
        other = []                                    # 同镜头、别的子类、还要改的行：R ✗ 时用来判断这条是不是还没改好
        for r in rows:
            rk = set(shot_keys(r["shot"], x.get("scope") or cdata.get("scenes") or []))
            if not keys & rk:
                continue
            if not same_sub(i, dim, sub, r, x):
                if r["sev"] in ("重出", "可剪"):
                    other.append(r)
                continue
            rows_out.append(r["raw"])
            if r["sev"] in ("重出", "可剪", "存疑"):
                still = True
                how.append(f"{x['id']} 问题表仍有：{r['sev']} · {r['sub']} · {r['evidence'][:60]}")
            else:
                how.append(f"{x['id']} 只剩记录级：{r['sub']} · {r['evidence'][:60]}")
        if dim and x.get("final_scores", {}).get(dim) is not None:
            f = x["final_scores"][dim]
            how.append(f"{x['id']} {dim} 最终 {f} 分")
            still = still or f <= 1
        mark = (x.get("must_result") or {}).get("R")
        if mark:
            how.append(f"{x['id']} R {mark}" + ("（这一类有上一轮的问题没改好）" if mark == "✗" else ""))
        if mark == "✗" and other:
            still = True
            how += [f"{x['id']} 同镜头仍有：{r['sev']} · {r['sub']} · {r['evidence'][:60]}" for r in other[:3]]
        if i.get("id") and i.get("solution_source") != "changes.md":
            for who, t in rtexts:
                mm = re.search(rf"(?<![A-Za-z0-9]){re.escape(i['id'])}(?!\d)", t)
                if mm:
                    snip = t[mm.start():mm.start() + 50]
                    how.append(f"{x['id']}{'__' + who if who else ''} R：{snip}")
                    still = still or bool(re.search(r"✗|未改|没改|仍|还没|没有改", snip))
    return {"status": "复核仍有问题" if still else "已复核通过", "run": rel(cdir), "how": _uniq(how) or ["这一类审完，没有同镜头同子类的问题行"],
            "rows": _uniq(rows_out)}


def build_corrections(run: Path, data: dict) -> dict:
    ep = REPO / data["target"]
    lay = layout(ep, data.get("scenes"))
    scenes = data.get("scenes") or lay["order"]
    child = find_child(run, data)
    fr = Frames()
    source = "issues.json"
    issues = [dict(x) for x in load_issues(run)]
    changes_md = ""
    if child and is_file(child[0] / "changes.md"):
        changes_md = rel(child[0] / "changes.md")
    if not issues:
        source = "推导（问题表）＋下一轮 changes.md"
        issues = derive_issues(run, data) if all(x.get("status") == "done" for x in data["items"]) else []
        for k, i in enumerate(issues, 1):
            i.update(id=f"I{k}", status="open", solution="", reason="", history=[])
    for i in issues:
        i["keys"] = shot_keys(" ".join(i.get("shots") or []), scenes)
    if source != "issues.json" and changes_md:
        solutions_from_changes(issues, read_text(REPO / changes_md), scenes)
    snap_frames = json.loads(read_text(run / SNAP / "first_frames.json")) if is_file(run / SNAP / "first_frames.json") else {}
    child_frames = (json.loads(read_text(child[0] / SNAP / "first_frames.json"))
                    if child and is_file(child[0] / SNAP / "first_frames.json") else {})
    shots = []
    for sid in scenes:
        cur_scene = lay["scenes"].get(sid) or {}
        before_scene = (json.loads(read_text(run / SNAP / f"filming_{sid}.json"))
                        if is_file(run / SNAP / f"filming_{sid}.json") else {})
        reviewed = sorted((p.parent.name.removeprefix(sid + "_") for p in InternalArchive.glob(run / "materials/shots", f"{sid}_*/spec.md")),
                          key=lambda x: int(re.sub(r"\D", "", x) or 0))
        ids = _uniq([x["id"] for x in before_scene.get("shots", [])] + reviewed + [x["id"] for x in cur_scene.get("shots", [])])
        for st in ids:
            key = f"{sid}_{st}"
            # 首帧
            vers = fr.versions(ep, sid, st)
            b = fr.pick(vers, want_sha=(snap_frames.get(key) or {}).get("sha256", "")) if key in snap_frames else fr.pick(vers, at=data["created_at"])
            b_how = "审查时的快照（sha 对上）" if key in snap_frames else f"审查开始（{data['created_at'].replace('T', ' ')}）时已在的那一版"
            if child:
                af = fr.pick(vers, want_sha=(child_frames.get(key) or {}).get("sha256", "")) if key in child_frames else fr.pick(vers, at=child[1]["created_at"])
                a_how = f"下一轮（{child[0].name}）审的那一版"
            else:
                af = fr.pick(vers); a_how = "现行首帧"
            frame = {"before": fr.out(b, b_how), "after": fr.out(af, a_how)}
            if key in snap_frames and not b:
                frame["note"] = "审查时那张首帧没有留档（sha 对不上任何现存版本）"
            frame["changed"] = bool(frame["before"] and frame["after"] and frame["before"]["sha256"] != frame["after"]["sha256"])
            # 分镜文字
            bs, bsrc = spec_at(run, sid, st)
            if child:
                cs, csrc = spec_at(child[0], sid, st)
            else:
                cs, csrc = None, ""
            if cs is None:
                cur = next((x for x in cur_scene.get("shots", []) if x.get("id") == st), None)
                cs, csrc = (spec_fields(cur) if cur else None), rel(ep / "_internal/scene_assets.json") + f"#{sid}"
            fields = []
            if bs is not None or cs is not None:
                bs, cs2 = bs or {}, cs or {}
                # 旧单的 spec.md 只有时长、出场和六行规格：只比这些字段，免得把 props / extras 当成新加的
                compare = [k for k, _ in SPEC_FIELDS if k in bs or k in cs2] if not bsrc.endswith("spec.md") and not csrc.endswith("spec.md") else \
                    [k for k, _ in SPEC_FIELDS if k in bs and k in cs2] if bs and cs2 else [k for k, _ in SPEC_FIELDS if k in bs or k in cs2]
                for k, name in SPEC_FIELDS:
                    if k not in compare:
                        continue
                    va, vb = bs.get(k, ""), cs2.get(k, "")
                    if va != vb:
                        fields.append({"field": k, "name": name, "before": va, "after": vb, "diff": text_diff(va, vb)})
            spec = {"before_source": bsrc, "after_source": csrc, "changed": bool(fields), "fields": fields,
                    **({"removed": True} if cs is None and bs is not None else {}), **({"added": True} if bs is None and cs is not None else {})}
            # prompt（只有新单有快照）
            prompt = None
            pb = run / SNAP / "prompts" / f"{key}.txt"
            if is_file(pb):
                pa = (child[0] / SNAP / "prompts" / f"{key}.txt") if child else None
                if not pa or not is_file(pa):
                    pa = REPO / cur["promptPath"] if cur and cur.get("promptPath") else None
                ta, tb = read_text(pb), read_text(pa) if pa and is_file(pa) else ""
                prompt = {"before_source": rel(pb), "after_source": rel(pa) if pa and is_file(pa) else "", "changed": ta != tb,
                          "diff": text_diff(ta, tb, pieces=False) if ta != tb else []}
            shots.append({"key": key, "scene": sid, "shot": st, "frame": frame, "spec": spec, **({"prompt": prompt} if prompt else {}),
                          "issues": [i["id"] for i in issues if key in i["keys"] and (i.get("solution") or i.get("status") != "open")]})
    by_key = {x["key"]: x for x in shots}
    cache: dict = {}
    corrections = []
    for i in issues:
        if not (i.get("solution") or "").strip():
            continue
        hist = i.get("history") or []
        frames_manual = i.get("frames") or []
        for f in frames_manual:
            for k in i["keys"]:
                if k in by_key:
                    by_key[k].setdefault("manual_frames", [])
                    if f not in by_key[k]["manual_frames"]:
                        by_key[k]["manual_frames"].append(f)
        pending = [k for k in i["keys"] if k in by_key and "首帧" in (i.get("solution") or "") and not by_key[k]["frame"]["changed"]]
        corrections.append({
            "id": i["id"], "level": i["level"], "law": i["law"], "category": i["category"], "item": i["item"], "dimension": i["dimension"],
            "shots": i.get("shots") or [], "keys": i["keys"], "scenes": _uniq([k.rsplit("_", 1)[0] for k in i["keys"]]) or
            next((x.get("scope", []) for x in data["items"] if x["id"] == i["item"]), []),
            "problem": re.sub(r"\s+", " ", i["problem"])[:160], "fix": i.get("fix", ""), "solution": i["solution"], "status": i["status"],
            "reason": i.get("reason", ""), "cost": i.get("cost", ""), "solution_source": i.get("solution_source", "fix"),
            **({"solution_line": i["solution_line"]} if i.get("solution_line") else {}),
            "history": [{"at": h.get("at", ""), "status": h.get("status", ""), "by": h.get("by", ""), **({"files": h["files"]} if h.get("files") else {})}
                        for h in hist],
            "files": i.get("files") or [], "frames": frames_manual,
            **({"frame_pending": pending} if pending else {}),
            "verification": verify_issue(i, child, cache)})
    def count(xs, key, names):
        return {n: sum(1 for x in xs if x[key] == n) for n in names}
    summary = {"issues": len(issues), "corrections": len(corrections), "by_level": count(corrections, "level", LEVELS),
               "by_status": count(corrections, "status", FIX_STATUS),
               "by_verification": {v: sum(1 for c in corrections if c["verification"]["status"] == v) for v in VERIFY},
               "shots": len(shots), "frames_changed": sum(x["frame"]["changed"] for x in shots), "specs_changed": sum(x["spec"]["changed"] for x in shots),
               "shots_touched": sum(1 for x in shots if x["frame"]["changed"] or x["spec"]["changed"] or x["issues"])}
    return {"run": data["id"], "dir": rel(run), "title": data.get("title", ""), "loop": data.get("loop", 1), "parent": data.get("parent", ""),
            "child": rel(child[0]) if child else "", "child_state": child[1].get("state", "") if child else "",
            "issues_source": source, "changes_md": changes_md, "has_snapshot": (run / SNAP).is_dir(),
            "summary": summary, "corrections": corrections, "shots": shots}


def corrections_md(doc: dict) -> str:
    s = doc["summary"]
    L = [f"# 修复记录：{doc['title']}", "",
         f"本轮审查单：`{doc['dir']}`" + (f"；下一轮：`{doc['child']}`（{doc['child_state']}）" if doc["child"] else "；还没开下一轮"), "",
         f"问题来源：{doc['issues_source']}" + (f"；方案来自 `{doc['changes_md']}`" if doc["issues_source"] != "issues.json" and doc["changes_md"] else ""), "",
         f"有方案的问题 {s['corrections']} / {s['issues']} 条；"
         + "，".join(f"{LEVEL_NAME[l]} {s['by_level'][l]}" for l in LEVELS) + "；"
         + "，".join(f"{v} {s['by_verification'][v]}" for v in VERIFY)
         + f"；首帧换了 {s['frames_changed']} 镜，分镜文字改了 {s['specs_changed']} 镜。", ""]
    by_id = {c["id"]: c for c in doc["corrections"]}
    for sid in _uniq([x["scene"] for x in doc["shots"]]):
        rows = [x for x in doc["shots"] if x["scene"] == sid and (x["frame"]["changed"] or x["spec"]["changed"] or x["issues"])]
        loose = [c for c in doc["corrections"] if not c["keys"] and sid in c["scenes"]]
        if not rows and not loose:
            continue
        L += [f"## {sid}", ""]
        for x in rows:
            fb, fa = x["frame"]["before"], x["frame"]["after"]
            L += [f"### {x['key']}", ""]
            if x["frame"]["changed"]:
                L.append(f"- 首帧：`{fb['path']}`（{fb['label']}）→ `{fa['path']}`（{fa['label']}）")
            elif fb:
                L.append(f"- 首帧没换（`{fb['path']}`）")
            for c in [by_id[k] for k in x["issues"] if k in by_id]:
                L.append(f"- **{c['id']}** [{LEVEL_NAME[c['level']]}·{c['status']}·{c['verification']['status']}] {c['category']}·{c['dimension']}：{c['problem'][:80]}")
                L.append(f"  - 方案：{c['solution']}")
                if c["files"]:
                    L.append("  - 改了：" + "、".join(f"`{f}`" for f in c["files"]))
            for f in x["spec"]["fields"]:
                L += [f"- 分镜「{f['name']}」改了：", "", "```diff", *f["diff"], "```", ""]
            L.append("")
        for c in loose:
            L += [f"### {sid} 整场 / 未指明镜头", "", f"- **{c['id']}** [{LEVEL_NAME[c['level']]}·{c['status']}·{c['verification']['status']}] "
                  f"{c['category']}·{c['dimension']}：{c['problem'][:80]}", f"  - 方案：{c['solution']}", ""]
    return "\n".join(L) + "\n"


def cmd_corrections(a: argparse.Namespace) -> int:
    run = resolve(a.run); data = load(run)
    doc = build_corrections(run, data)
    old = json.loads(read_text(run / CORR_JSON)) if is_file(run / CORR_JSON) else {}
    old_at = old.pop("generated_at", "")
    doc_at = old_at if old_at and old == doc else now()       # 内容没变就不改时间：重跑幂等
    write_text(run / CORR_JSON, json.dumps({"generated_at": doc_at, **doc}, ensure_ascii=False, indent=1))
    write_text(run / CORR_MD, corrections_md(doc))
    if old_at != doc_at:
        data["log"].append({"at": now(), "event": "corrections", "note": f"修复页：{doc['summary']['corrections']} 条方案、首帧换了 {doc['summary']['frames_changed']} 镜"})
        data["corrections"] = CORR_JSON
        save(run, data)
    s = doc["summary"]
    print(f"修复页：{rel(run / CORR_MD)}（有方案 {s['corrections']}/{s['issues']} 条；首帧换了 {s['frames_changed']} 镜、分镜改了 {s['specs_changed']} 镜；"
          + "，".join(f"{v} {s['by_verification'][v]}" for v in VERIFY) + "）" + ("" if old_at != doc_at else "（内容没变）"))
    return 0


def scene_of(key: str) -> str | None:
    match = re.fullmatch(r"([a-zA-Z0-9_-]+_s[1-9][0-9]*)_st[1-9][0-9]*", key)
    return match.group(1) if match else None


def report_errors(run: Path, data: dict) -> list[str]:
    errors = []
    for item in data["items"]:
        slot = item["slots"]["a"]
        path = (run / slot.get("report", "")).resolve()
        if (item.get("status") != "done" or slot.get("status") != "done"
                or not slot.get("model") or slot.get("by") != f"{slot.get('model')}/{item['id']}__a"
                or not path.is_relative_to(run.resolve())
                or not slot.get("report") or not is_file(path)
                or sha(path) != slot.get("report_sha")):
            errors.append(item["id"])
    return errors


def can_submit(ep: Path, keys: list[str]) -> tuple[bool, str]:
    """Check independent review of the exact qualified shots. This never authorizes generation."""
    from tools import scene_assets

    if not keys or any(not scene_of(key) for key in keys):
        return False, "须提供包含分集、场次和镜号的 productionKey"
    try:
        ep = ep.resolve()
        doc = scene_assets.load(ep)
        scene_assets.check_coverage(ep, doc)
        registered = {shot.productionKey for scene in doc.scenes.values() for shot in scene.shots}
        if set(keys) - registered:
            return False, "有未登记的镜头：" + "、".join(sorted(set(keys) - registered))
        latest_by_scene = {}
        for path in sorted(reviews_dir(ep).glob(f"{ep.name}_*/{CHECKLIST}")):
            data = json.loads(path.read_bytes())
            if data.get("stage") != "pregen" or (REPO / data["target"]).resolve() != ep:
                continue
            for sid in data.get("scenes", []):
                stamp = (data.get("created_at", ""), path.parent.name)
                if sid not in latest_by_scene or stamp > latest_by_scene[sid][0]:
                    latest_by_scene[sid] = (stamp, path.parent, data)
        errors = []
        checked = set()
        for sid in sorted({scene_of(k) for k in keys}):
            if sid not in latest_by_scene:
                errors.append(f"{sid} 缺少独立审查，请按当前材料开 --stage pregen 审查单")
                continue
            _, run, data = latest_by_scene[sid]
            if run in checked:
                continue
            checked.add(run)
            if not current_review(data) or not data.get("gate_stage"):
                errors.append(f"{run.name} 不是有效的出片前独立单审")
            elif data.get("state") != "已收轮" or (data.get("verdict") or {}).get("result") != "可出片":
                errors.append(f"{run.name} 尚未收轮通过")
            elif stale_files(data):
                errors.append(f"{run.name} 被审材料已变，须按当前版本复审")
            elif broken := report_errors(run, data):
                errors.append(f"{run.name} 审稿证据缺失或已变：" + "、".join(broken))
            elif not is_file(run / ISSUES_JSON) or auto_verdict(run, data, load_issues(run))["result"] != "可出片":
                errors.append(f"{run.name} 缺问题清单或仍有严重问题")
        if errors:
            return False, "出片前审查未通过：" + "；".join(errors)
    except (OSError, ValueError, TypeError, KeyError, IndexError) as err:
        return False, f"出片前审查材料无效：{err}"
    return True, "出片前独立审查通过。生成仍须本批清单授权。"


def cmd_can_submit(a: argparse.Namespace) -> int:
    ok, msg = can_submit(resolve(a.target), a.keys)
    print(msg)
    return 0 if ok else 1


def cmd_list(a: argparse.Namespace) -> int:
    p = resolve(a.target)
    if p.name == "reviews" and p.parent.name == "_internal":
        root, ep = p, None
    elif p.parent.name == "episodes":
        root, ep = reviews_dir(p), p.name
    else:
        root, ep = p / "_internal" / "reviews", None
    rows = []
    for q in sorted(root.glob(f"*/{CHECKLIST}")):
        d = json.loads(q.read_text(encoding="utf-8"))
        if ep and d.get("episode") != ep:
            continue
        done = sum(x["status"] == "done" for x in d["items"])
        rows.append(f"{d['id']:<40} {d['state']:<8} 第{d.get('loop', 1)}轮 {done}/{len(d['items'])}  {d['title']}")
    print("\n".join(rows) if rows else "（没有审查单）")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("new"); n.add_argument("target"); n.add_argument("--stage", default="")
    n.add_argument("--runner", "--reviewer", default="auto", choices=("auto", "kimi", "codex"))
    n.add_argument("--scenes", default=""); n.add_argument("--title", default=""); n.add_argument("--known", default="")
    n.add_argument("--author", default=""); n.add_argument("--no-materials", action="store_true")
    n.add_argument("--after", default="", help="上一轮审查单目录：开下一轮（最多 roster.max_loops 轮）")
    n.add_argument("--changes", default="", help="--after 时必填：这轮之后改了什么（文件路径或文字）")
    t = sub.add_parser("tick"); t.add_argument("run"); t.add_argument("item"); t.add_argument("--report", required=True)
    t.add_argument("--by", required=True); t.add_argument("--note", default="", help="可选备注（如补登说明），写进清单并在管理站显示")
    t.add_argument("--slot", choices=("a",), default="a")
    f = sub.add_parser("fail"); f.add_argument("run"); f.add_argument("item"); f.add_argument("--note", required=True)
    f.add_argument("--slot", choices=("a",), default="a")
    iss = sub.add_parser("issues"); iss.add_argument("run")
    fx = sub.add_parser("fix"); fx.add_argument("run"); fx.add_argument("issue"); fx.add_argument("--solution", required=True)
    fx.add_argument("--status", default="planned", choices=["planned", "implemented", "wontfix"]); fx.add_argument("--reason", default="")
    fx.add_argument("--file", action="append", help="这次修复改了的文件（可多次）"); fx.add_argument("--by", default="", help="谁改的")
    fx.add_argument("--before", action="append", help="旧图（与 --after 成对，可多次）"); fx.add_argument("--after", action="append", help="新图")
    co = sub.add_parser("corrections"); co.add_argument("run")
    for name in ("status", "gate"):
        s = sub.add_parser(name); s.add_argument("run")
    c = sub.add_parser("conclude"); c.add_argument("run"); c.add_argument("--verdict", default=""); c.add_argument("--note", default="")
    c.add_argument("--accept-fixes", action="store_true", help="最后一轮：修复落地后按修复后的材料收轮（严重与主要问题须都已登记处理），修复由用户出片前审")
    dp = sub.add_parser("dispatch"); dp.add_argument("run"); dp.add_argument("item")
    for flag in ("--runner", "--model", "--prompt-file", "--reply-file", "--skills", "--context", "--note", "--at"):
        dp.add_argument(flag, default="")
    dp.add_argument("--slot", choices=("a",), default="a")
    li = sub.add_parser("list"); li.add_argument("target")
    cs = sub.add_parser("can-submit"); cs.add_argument("target"); cs.add_argument("keys", nargs="+")
    a = ap.parse_args(argv)
    _call = lambda: {"new": cmd_new, "tick": cmd_tick, "fail": cmd_fail, "conclude": cmd_conclude,
            "list": cmd_list, "can-submit": cmd_can_submit, "dispatch": cmd_dispatch,
            "issues": cmd_issues, "fix": cmd_fix, "corrections": cmd_corrections}.get(a.cmd, lambda x: cmd_status(x, gate=a.cmd == "gate"))(a)
    _run = getattr(a, "run", "") or ("" if a.cmd in ("new", "list", "can-submit") else getattr(a, "target", ""))
    if _run and (resolve(_run) / CHECKLIST).is_file():
        with RunLock(resolve(_run)):
            if a.cmd not in ("status", "gate"):
                require_current(load(resolve(_run)))
            return _call()
    return _call()


if __name__ == "__main__":
    sys.exit(main())
