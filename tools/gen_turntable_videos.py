# -*- coding: utf-8 -*-
"""核对人物建立视频所需素材，或按既有任务号补收。此入口不创建视频。"""
from __future__ import annotations

import argparse
import ctypes
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
from tools import gen_char_images as gci  # noqa: E402  views 锚点帧在哪
from tools import props_lib  # noqa: E402
from projects.ai_video_management.libs.common.asset_group import character_dirs, find_character_dir  # noqa: E402

DELETED = REPO / "ai_videos" / "_deleted"
from tools.service_request import RequestLog
LOG_TARGET: Path | None = None
CLI = Path.home() / "bin" / "dreamina.exe"
FRONT_S = 0.5
POLL_EVERY = 10
POLL_MAX = 1200
LEDGER = ".turntable_jobs.json"
LOCK = ".char_assets.lock"            # 一部剧同时只许一个进程出人物资产（char_assets.py 整轮持有）
REF_ITEM = re.compile(r"`([^`]+?)=>@`")
PROP_REF = re.compile(r"(p\d+)_")
SPEC = re.compile(r"^(?:比例|画幅)[:：].*?(\d+:\d+).*?时长[:：]?\s*(\d+)\s*(?:秒|s)", re.M)
REEL = "video.mp4"                     # webapp 截出来的 2 s 片段，不是原始建立视频
QUIET_DB = -50.0                       # 有 `## 叫声设计` 的卡，整条平均响度低于它＝叫声没出来（实测 m6 写「几乎听不见」出片约 −75 dB）
CRY = "## 叫声设计"


def chars_dir(drama: str) -> Path:
    d = REPO / "ai_videos" / drama / "2_世界观人设" / "characters"
    if not d.is_dir():
        raise SystemExit(f"没有 {d.relative_to(REPO)}（--drama 相对 ai_videos/，如 shengji_zhilu、xianjian_yi/xj1）")
    return d


def chars_root(d: Path) -> Path:
    """卡目录所属的 characters/（卡可能在一层分组目录下）：账本与锁都在这一层。"""
    return next(p for p in d.parents if p.name == "characters")


def creature_sound(d: Path) -> dict | None:
    """非人生物的叫声（szzl follow-up 041）：卡里 `## 叫声设计` 一节是唯一出处；参考录音 ＝ `ref/audio/*.mp3`。
    录音只收许可干净的真实世界录音，文件名带「不挂建立视频」的不挂。"""
    text = (d / (d.name + ".md")).read_text(encoding="utf-8")
    i = text.find(CRY)
    if i < 0:
        return None
    j = text.find("\n## ", i + 1)
    sec = text[i:j if j >= 0 else len(text)]
    field = {k: (re.search(r"^- \*\*%s\*\*[：:](.+)$" % k, sec, re.M) or [None, ""])[1].strip() for k in ("说话", "声音", "负向")}
    if not field["声音"]:
        raise SystemExit("%s：`%s` 一节没有 `- **声音**：` 行" % (d.name, CRY))
    refs = sorted(p for p in (d / "ref" / "audio").glob("*.mp3") if "不挂建立视频" not in p.name)
    return {"speaks": field["说话"].startswith("是"), "sound": field["声音"].removeprefix("声音：").strip(),
            "neg": [n.strip() for n in re.split(r"[，,、]", field["负向"]) if n.strip()], "refs": refs}


def cli(*args: str, timeout: int = 300, target: Path | None = None) -> dict | list | None:
    p = RequestLog(target or LOG_TARGET or os.environ["REQUEST_LOG_TARGET"]).cli([str(CLI), *args], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    raw = (p.stdout or "") + (p.stderr or "")
    for o, c in (("{", "}"), ("[", "]")):
        i = raw.find(o)
        if i >= 0:
            try:
                return json.loads(raw[i:raw.rfind(c) + 1])
            except json.JSONDecodeError:
                continue
    return None


def originals(d: Path) -> list[Path]:
    """文件夹里的原始建立视频，新的在前。"""
    return sorted((p for p in d.iterdir() if p.is_file() and p.suffix.lower() == ".mp4" and p.name != REEL
                   and not p.name.endswith(".part.mp4")), key=lambda p: -p.stat().st_mtime)


def has_block(d: Path) -> bool:
    text = (d / f"{d.name}.md").read_text(encoding="utf-8")
    return re.search(r"```text\n%s_turntable\n" % re.escape(d.name), text) is not None


def portrait(d: Path) -> Path:
    for p in (d / f"{d.name}.png", gci.anchor_frame(d, "front")):
        if p.is_file():
            return p
    if vids := originals(d):
        out = Path(tempfile.gettempdir()) / "turntable_front" / f"{d.name}_front.png"
        out.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(FRONT_S), "-i", str(vids[0]), "-frames:v", "1", str(out)],
                       check=True)
        return out
    raise SystemExit(f"{d.name}：没有立绘、views 正面帧，也没有旧建立视频可截")


def prop_image(d: Path, name: str) -> Path:
    """参考行里的 `p{N}_…` 项 → 该道具的锚点图。"""
    pd = props_lib.find(d, PROP_REF.match(name).group(1))
    img = pd / f"{pd.name}.png" if pd else None
    if img is None or not img.is_file():
        raise SystemExit(f"{d.name}：参考行的道具 {name} 没有锚点图（props/…/{{目录名}}.png）")
    return img


def job(d: Path) -> tuple[str, list[Path], list[Path], str, str, int]:
    """(落盘 stem, 立绘 + 道具锚点图, 声音参考, 送审 prompt, 画幅, 时长)。"""
    text = (d / f"{d.name}.md").read_text(encoding="utf-8")
    m = re.search(r"```text\n(%s_turntable\n.*?)```" % re.escape(d.name), text, re.S)
    if not m:
        raise SystemExit(f"{d.name}：卡里没有 `{d.name}_turntable` 的 text 块（按人物卡模板写进卡里）")
    stem, body = m.group(1).rstrip("\n").split("\n", 1)
    spec = SPEC.search(body)
    if not spec:
        raise SystemExit(f"{d.name}：prompt 里没有「比例：画幅 X:Y，时长 N 秒」")
    cry = creature_sound(d)
    audio = cry["refs"][:3] if cry else []
    ref = next((l for l in body.split("\n") if re.match(r"参考[:：]", l)), None)
    items = REF_ITEM.findall(ref) if ref else []
    props = []
    for name in items[1:]:
        if not PROP_REF.match(name):
            break
        props.append(prop_image(d, name))
    if ref is None or len(items) != 1 + len(props) + len(audio):
        raise SystemExit(f"{d.name}：参考行要有 {1 + len(props) + len(audio)} 项 `名字=>@`"
                         f"（立绘 + {len(props)} 件道具 + 叫声录音），实际 {ref!r}")
    extra = [p for p in props_lib.character_props(d) if p not in props]
    if extra:
        image_items = items[:1 + len(props)] + [p.stem for p in extra]
        items = image_items + items[1 + len(props):]
        props.extend(extra)
        updated = "参考: " + "、".join(f"`{name}=>@`" for name in items)
        body = body.replace(ref, updated)
        ref = updated
    if props_lib.character_prop_keys(d):
        body += "\n固定武器：形制、构件结构、材质、配色以随附武器图为准；持有数量按人物卡，同款单件母版可按规定持有多件。立绘只锁人物，不能覆盖独立武器图，运动中不得变形或增减。"
    tags = iter(["@图片%d" % (i + 1) for i in range(1 + len(props))] + ["@音频%d" % (i + 1) for i in range(len(audio))])
    body = body.replace(ref, REF_ITEM.sub(lambda x: f"`{x.group(1)}=>{next(tags)}`", ref))
    return stem, [portrait(d), *props], audio, body, spec.group(1), int(spec.group(2))


def ledger(chars: Path, sid: str | None = None, key: str | None = None) -> dict[str, str]:
    path = chars / LEDGER
    d = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    if sid and key:
        d[sid] = key
        path.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    return d


def alive(pid: int) -> bool:
    if sys.platform == "win32":        # os.kill(pid, 0) 在 Windows 上是 TerminateProcess，不能拿来探活
        k32 = ctypes.windll.kernel32
        h = k32.OpenProcess(0x1000, False, pid)
        if not h:
            return False
        code = ctypes.c_ulong()
        k32.GetExitCodeProcess(h, ctypes.byref(code))
        k32.CloseHandle(h)
        return code.value == 259       # STILL_ACTIVE
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


class DramaLock:
    """一部剧同时只许一个进程出建立视频；锁主已死就接管。"""

    def __init__(self, chars: Path) -> None:
        self.path = chars / LOCK

    def __enter__(self) -> "DramaLock":
        for _ in range(2):
            try:
                fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                os.write(fd, str(os.getpid()).encode())
                os.close(fd)
                return self
            except FileExistsError:
                pid = int(self.path.read_text(encoding="utf-8").strip() or 0)
                if alive(pid):
                    raise SystemExit(f"另一个进程（PID {pid}）正在给这部剧出人物资产，等它跑完再来（锁 {self.path.name}）")
                self.path.unlink(missing_ok=True)
        raise SystemExit(f"拿不到锁 {self.path}")

    def __exit__(self, *exc: object) -> None:
        self.path.unlink(missing_ok=True)


def land(url: str, d: Path, stem: str) -> int:
    dst = d / f"{stem}.mp4"
    part = d / f"{stem}.part.mp4"
    for i in range(4):
        try:
            RequestLog(dst).download("dreamina", url, part, timeout=300, attempt=i + 1)
            break
        except OSError:
            if i == 3:
                raise
            time.sleep(10 * (i + 1))
    for old in originals(d):
        if old.name == part.name:
            continue
        bin_ = DELETED / old.relative_to(REPO / "ai_videos")
        if bin_.exists():
            bin_ = bin_.with_name(f"{old.stem}_{time.strftime('%Y%m%d-%H%M%S')}{old.suffix}")
        bin_.parent.mkdir(parents=True, exist_ok=True)
        old.replace(bin_)
    part.replace(dst)
    return dst.stat().st_size


def mean_db(mp4: Path) -> float:
    p = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(mp4), "-af", "volumedetect", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    m = re.search(r"mean_volume: (-?[\d.]+) dB", p.stderr)
    return float(m.group(1)) if m else -120.0


def verdict(d: Path, stem: str, note: str) -> str:
    """从落盘的成片回读：有叫声设计的卡，整条近乎静音就判不通过（文件留着，是当前最好的一条）。"""
    db = mean_db(d / f"{stem}.mp4")
    if creature_sound(d) and db < QUIET_DB:
        return f"近乎静音 {stem}.mp4 平均 {db:.0f} dB < {QUIET_DB:.0f}：叫声没出来——卡里 `声音` 的音量措辞改成「比谁低一截、但听得见」再重出"
    return f"OK {stem}.mp4 {note} · 平均 {db:.0f} dB"


def video_url(r: dict) -> str | None:
    vids = (r.get("result_json") or {}).get("videos") or []
    return vids[0].get("video_url") if vids else None


def wait(sid: str, d: Path, stem: str) -> str:
    t0 = time.time()
    while time.time() - t0 < POLL_MAX:
        r = cli("query_result", f"--submit_id={sid}", timeout=120, target=d) or {}
        st = r.get("gen_status") if isinstance(r, dict) else None
        if st == "success" and video_url(r):
            kb = land(video_url(r), d, stem) // 1024
            return verdict(d, stem, f"{kb} KB {time.time() - t0:.0f}s")
        if st == "fail":
            return f"失败：{str(r.get('fail_reason'))[:300]}"
        time.sleep(POLL_EVERY)
    return f"超时（已记账 {sid[:8]}，稍后 --harvest）"


def pending(chars: Path, name: str) -> str | None:
    """账里这张卡还在生成的任务（别的进程提交的、或本进程超时放手的）：等它，不重提（一条 80 分）。
    已成功的不算——落盘后被删掉的旧片不该收回来；超时后成功的走 --harvest。"""
    for sid in reversed([s for s, n in ledger(chars).items() if n == name]):
        r = cli("query_result", f"--submit_id={sid}", timeout=120, target=chars) or {}
        if isinstance(r, dict) and r.get("gen_status") == "querying":
            return sid
    return None


def harvest(chars: Path, only: list[str] | None = None, force: bool = False) -> None:
    """收回超时 / 下载断线的任务。`--force --only` 时连已有旧片的卡也收（重出后下载断线，旧片还占着文件名；
    dota_yingxiong follow-up 066 实测 m2），收回后旧片照常挪进 _deleted/。"""
    latest = {name: sid for sid, name in ledger(chars).items()}   # 同卡多次提交只收最新一条
    for name, sid in latest.items():
        if only and name.split("_")[0] not in only:
            continue
        d = find_character_dir(chars, name) or chars / name
        stem = f"{name}_turntable"
        if (d / f"{stem}.mp4").is_file() and not (force and only):
            continue
        r = cli("query_result", f"--submit_id={sid}", timeout=120, target=d) or {}
        if isinstance(r, dict) and r.get("gen_status") == "success" and video_url(r):
            print(f"  {name}: 补收 · " + verdict(d, stem, f"{land(video_url(r), d, stem) // 1024} KB"))


def todo(chars: Path, only: list[str], cry: bool = False, force: bool = False) -> list[Path]:
    """要出片的卡：有卡、有 turntable 块、有立绘（或可退的正面帧），且还没有原始建立视频（--force 除外）。"""
    return [d for d in sorted(character_dirs(chars), key=lambda d: d.name) if (d / f"{d.name}.md").is_file()
            and (not only or d.name.split("_")[0] in only) and (not cry or creature_sound(d))
            and has_block(d) and (force or not originals(d))]


def main() -> int:
    global LOG_TARGET
    ap = argparse.ArgumentParser()
    ap.add_argument("--drama", required=True, help="相对 ai_videos/，如 shengji_zhilu")
    ap.add_argument("--only", default="", help="逗号分隔的卡号，如 m2,c12")
    ap.add_argument("--harvest", action="store_true", required=True, help="只收回已登记任务")
    args = ap.parse_args()
    chars = chars_dir(args.drama)
    LOG_TARGET = chars
    with DramaLock(chars):
        harvest(chars, [s for s in args.only.split(",") if s])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
