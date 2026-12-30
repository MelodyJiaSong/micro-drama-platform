# -*- coding: utf-8 -*-
"""整集音频预览：出视频前，经 media_generation_service 的远程声音能力按人物音色合成对白，
排成一条音轨供用户听审；时间轴就是之后出视频的每镜时长与台词起点。

    python tools/audio_preview.py build <清单.json> [--lang zh|en] [--force-qa]
    python tools/audio_preview.py from-filming <集目录> [--lang en]      # 短剧：由分集主版生成清单，再 build

清单（输入，代理或适配脚本写）：
    title, path（预览页的路径：知识点目录或集目录）, lang（缺省 zh）
    voices   {说话人: {voice_id: 服务目录中的远程音色 ID}}；没有指定音色的说话人用 voices["*"]
    say      {写法: 念法}：只在送去配音时替换（多音字「栅极」→「珊极」），页面上的台词不变
    defaults {lead 0.6, gap 0.35, tail 0.8, min 4, max 15}（秒；每镜可覆盖 lead / tail / min）
    scenes[] {id, title, subtitle?, shots[] {id, title, image?, video?, note?, lead?, tail?, min?, lines[] {speaker, text}}}
    video 是可选的本地示意动画；预览页以整集音频为主时钟同步播放、暂停和跳转，image 作为 poster 与静帧回退。
    links[]  {label, path}；notes[] {title, items[]}

产物（{path}/audio/preview[/<lang>]/）：lines/<说话人>/ 逐句配音与 takes.json（生成与检查状态），
preview.wav / preview.m4a，timeline.json（每镜 start、duration、台词相对起止——出视频的时长契约）；
{path}/audio_preview[.<lang>].json 给管理站 `/episode-preview?path=<path>&audio=1` 读（成片模式的 audio 变体）。
每镜时长 = 起势 + 各句 + 句间停顿 + 收尾，向上取整秒，不少于 min；超过当前作品的 max 就报出来，要拆镜。
所有声音环节不用本地模型；没有远程 ASR 时明确记为未做，实际听感由用户审。本地只做混音、剪辑与格式转换。预览不进成片。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tools"))
from edu_video import SR, trimmed  # noqa: E402
from tools.media_client import MediaClient  # noqa: E402
from tools.service_request import RequestLog  # noqa: E402

MEDIA_AUDIO_PY = Path(sys.executable)
DEFAULTS = {"lead": 0.6, "gap": 0.35, "tail": 0.8, "min": 4, "max": 15}
ATTEMPTS = [1, 2, 3]
PROVIDER_BATCH_SIZE = 6
LIMIT = {"zh": 0.15, "en": 0.20}      # 回听错率超过才增加生成尝试
NOTE_RE = re.compile(r"[（(][^）)]*[）)]")
SAY_RE = re.compile(r"\{([^|{}]*)\|([^{}]*)\}")      # 讲稿的 `{显示|念法}`（与 edu_video.py 同）


def rel(p: Path) -> str:
    return p.resolve().relative_to(REPO).as_posix()


def clean(text: str) -> str:
    """去掉台词里写给作者的括号备注（「（倒扣朝向待核）」），只留要念的字。"""
    return re.sub(r"\s+", " ", NOTE_RE.sub("", text)).strip()


def display(text: str) -> str:
    """页面与字幕上的写法：`{显示|念法}` 取显示。"""
    return SAY_RE.sub(r"\1", clean(text))


def spoken(spec: dict, text: str) -> str:
    """送去配音的写法：`{显示|念法}` 取念法，再按清单 say 把多音字换成同音字（模型把「栅极」念成 zhà jí）。"""
    text = SAY_RE.sub(r"\2", clean(text))
    for a, b in spec.get("say", {}).items():
        text = text.replace(a, b)
    return text


def slug(speaker: str) -> str:
    return "v_" + hashlib.sha1(speaker.encode("utf-8")).hexdigest()[:8]


def line_id(speaker: str, text: str) -> str:
    return "l_" + hashlib.sha1(f"{speaker}\n{text}".encode("utf-8")).hexdigest()[:10]


def current_generation(spec: dict, out: Path) -> dict:
    generation = dict(spec.get("generation") or {})
    review_rejected = bool(spec.get("review_rejected") or generation.get("review_rejected"))
    if generation.get("model") and not review_rejected:
        return generation
    client = MediaClient()
    catalog = RequestLog(out).invoke("media_generation_service", "GET /v1/models", {},
                                     lambda: client.request("GET", "/v1/models"))
    generation["model"] = catalog["review_fallback_voice_model" if review_rejected else "default_voice_model"]
    generation["review_rejected"] = review_rejected
    return generation


def voice_for(spec: dict, speaker: str) -> dict:
    voice = spec["voices"].get(speaker) or spec["voices"].get("*")
    if not voice:
        raise SystemExit(f"说话人「{speaker}」没有远程音色（voices 里也没有 \"*\"）")
    if not str(voice.get("voice_id", "")).strip():
        raise SystemExit(f"说话人「{speaker}」缺 voice_id；旧本地声样克隆清单已停用")
    return voice


def generation_spec(voice: dict, items: list[dict], previous: dict, generation: dict | None = None) -> dict:
    retry = {k: previous[k] for k in ("retry_of", "retry_reason", "retry_lines", "retry_by_line") if k in previous}
    normalized = [{k: v for k, v in item.items() if k != "seeds"} |
                  {"attempts": item.get("attempts", item.get("seeds", [1]))} for item in items]
    selected_voice = {"voice_id": voice["voice_id"]}
    if voice.get("review_voice_id"):
        selected_voice["review_voice_id"] = voice["review_voice_id"]
    return retry | {"voice": selected_voice, "items": normalized} | ({"generation": generation} if generation else {})


def synthesize(spec: dict, out: Path, lang: str, force_qa: bool) -> dict[str, dict]:
    """逐句经媒体服务生成；不使用本地模型，未做远程 ASR 时明确记为未检查。"""
    wanted: dict[str, dict[str, str]] = {}
    for sc in spec["scenes"]:
        for sh in sc["shots"]:
            for ln in sh.get("lines", []):
                text = spoken(spec, ln["text"])
                if text:
                    wanted.setdefault(ln["speaker"], {})[line_id(ln["speaker"], text)] = text
    takes_path = out / "lines" / "takes.json"
    takes_path.parent.mkdir(parents=True, exist_ok=True)
    takes = json.loads(takes_path.read_text(encoding="utf-8")) if takes_path.exists() else {}
    generation = current_generation(spec, out) if wanted else dict(spec.get("generation") or {})
    model = generation.get("model", "")
    for speaker, items in wanted.items():
        vdir = out / "lines" / slug(speaker)
        vdir.mkdir(parents=True, exist_ok=True)
        voice = voice_for(spec, speaker)
        expected_voice = voice["review_voice_id"] if generation.get("review_rejected") else voice["voice_id"]

        def review(attempts: list[int]) -> None:
            for i, text in items.items():
                if i not in takes:
                    continue
                take = takes[i]
                tried = take.get("tried") or [take.get("attempt", take.get("seed", 1))]
                attempt = take.get("attempt", take.get("seed", tried[-1]))
                wav = vdir / f"{i}_s{attempt}.wav"
                if not wav.exists():
                    raise SystemExit(f"{speaker} {i} 没有可检查音频")
                takes[i] = take | {"wav": rel(wav), "attempt": attempt, "seed": attempt,
                                   "cer": None, "heard": "", "qa_status": "not_run_no_remote_asr",
                                   "speaker": speaker, "text": text, "voice_id": expected_voice,
                                   "model": model, "tried": tried}
                print(f"  {i} 远程音频已下载；未做 ASR，需用户听审", flush=True)

        for attempts in ([ATTEMPTS[0]], ATTEMPTS):
            if len(attempts) == 1:
                todo = {i: t for i, t in items.items() if i not in takes or takes[i].get("text") != t
                        or takes[i].get("voice_id") != expected_voice or takes[i].get("model") != model}
            else:
                todo = {i: t for i, t in items.items() if takes[i].get("cer") is not None and takes[i]["cer"] > LIMIT[lang]
                        and len(takes[i].get("tried", [])) < len(ATTEMPTS)}
            if todo:
                batch_size = max(1, PROVIDER_BATCH_SIZE // len(attempts))
                ordered = list(todo.items())
                for batch_start in range(0, len(ordered), batch_size):
                    batch = ordered[batch_start:batch_start + batch_size]
                    gpath = vdir / "gen.json"
                    previous = json.loads(gpath.read_text(encoding="utf-8")) if gpath.exists() else {}
                    gen = generation_spec(voice, [{"id": i, "text": t, "attempts": attempts} for i, t in batch],
                                          previous, generation)
                    gpath.write_text(json.dumps(gen, ensure_ascii=False, indent=1), encoding="utf-8")
                    print(f"配音 {speaker}：{len(batch)} 句 × 尝试 {attempts}", flush=True)
                    subprocess.run([str(MEDIA_AUDIO_PY), str(REPO / "tools/media_audio.py"), str(gpath),
                                    *[i for i, _ in batch]], cwd=REPO, check=True)
                    for i, text in batch:
                        attempt = attempts[-1]
                        wav = vdir / f"{i}_s{attempt}.wav"
                        if not wav.exists():
                            raise SystemExit(f"{speaker} {i} 没有出声")
                        takes[i] = {"wav": rel(wav), "attempt": attempt, "seed": attempt, "cer": None,
                                    "heard": "", "qa_status": "not_run", "speaker": speaker, "text": text,
                                    "voice_id": voice["voice_id"], "model": model, "tried": attempts}
                    takes_path.write_text(json.dumps(takes, ensure_ascii=False, indent=1), encoding="utf-8")
            if todo or len(attempts) == 1:
                review(attempts)
                takes_path.write_text(json.dumps(takes, ensure_ascii=False, indent=1), encoding="utf-8")
    for i, take in takes.items():
        take["seconds"] = round(len(trimmed(REPO / take["wav"])) / SR, 3)
    takes_path.write_text(json.dumps(takes, ensure_ascii=False, indent=1), encoding="utf-8")
    return takes


def model_max_seconds(spec: dict) -> int:
    from tools.previz.seedance_ref import MODEL_ALIASES, MODEL_LIMITS
    path = (REPO / spec["path"]).resolve()
    for parent in (path, *path.parents):
        if parent == REPO:
            break
        workflow = parent / "workflow.json"
        if workflow.is_file():
            settings = json.loads(workflow.read_text(encoding="utf-8")).get("prompt", {})
            model = settings.get("model", "seedance2.5")
            model = MODEL_ALIASES.get(model, model)
            return MODEL_LIMITS.get(model, {}).get("max_seconds", DEFAULTS["max"])
    return DEFAULTS["max"]


def layout(spec: dict, takes: dict[str, dict]) -> tuple[list[dict], float]:
    """排时间轴。每镜：起势 + 各句（句后 gap，另加该句 pause）+ 收尾，向上取整秒、不少于 min。
    defaults.split = true 时（没有定好镜头的系列，如教学视频按讲稿段落排），一段超过 max 就按句拆成几镜（`<镜>-1`、`-2`…，
    每镜不超过 max，句子不拆开）；不开时只标 over_max，由人决定拆镜（短剧的镜头是分镜定的）。"""
    d = DEFAULTS | spec.get("defaults", {})
    if "max" not in spec.get("defaults", {}):
        d["max"] = model_max_seconds(spec)
    shots, t0 = [], 0.0

    def emit(sc: dict, sh: dict, sid: str, items: list[tuple[dict, dict]], lead: float, tail: float) -> None:
        nonlocal t0
        t, lines = lead, []
        for ln, tk in items:
            text = display(ln["text"])
            lines.append({"speaker": ln["speaker"], "text": text, "start": round(t, 2), "end": round(t + tk["seconds"], 2),
                          "wav": tk["wav"], "cer": tk["cer"]})
            t += tk["seconds"] + d["gap"] + float(ln.get("pause", 0))
        need = (t - d["gap"] if lines else t) + tail
        dur = max(sh.get("min", d["min"]), math.ceil(need - 1e-6))
        shots.append({"scene": sc["id"], "id": sid, "src": sh["id"], "title": sh.get("title", sh["id"]), "start": round(t0, 2),
                      "duration": dur, "speech_need": round(need, 2), "over_max": dur > d["max"], "lines": lines})
        t0 += dur

    for sc in spec["scenes"]:
        for sh in sc["shots"]:
            lead, tail = sh.get("lead", d["lead"]), sh.get("tail", d["tail"])
            items = [(ln, takes[line_id(ln["speaker"], spoken(spec, ln["text"]))]) for ln in sh.get("lines", []) if clean(ln["text"])]
            cost = [tk["seconds"] + d["gap"] + float(ln.get("pause", 0)) for ln, tk in items]
            if not d.get("split") or lead + sum(cost) - d["gap"] + tail <= d["max"]:
                emit(sc, sh, sh["id"], items, lead, tail)
                continue
            chunks, cur, acc = [], [], 0.0
            for it, c in zip(items, cost):
                first = not chunks and not cur
                budget = d["max"] - (lead if first else d["lead"]) - d["tail"]
                if cur and acc + c - d["gap"] > budget:
                    chunks.append(cur); cur, acc = [], 0.0
                cur.append(it); acc += c
            chunks.append(cur)
            for k, ch in enumerate(chunks, 1):
                emit(sc, sh, f"{sh['id']}-{k}", ch, lead if k == 1 else d["lead"], tail if k == len(chunks) else d["tail"])
    return shots, t0


def mix(shots: list[dict], total: float, out: Path) -> Path:
    y = np.zeros(int(math.ceil(total * SR)) + SR // 10, dtype=np.float32)
    for sh in shots:
        for ln in sh["lines"]:
            x = trimmed(REPO / ln["wav"])
            a = int((sh["start"] + ln["start"]) * SR)
            y[a:a + len(x)] += x[: len(y) - a]
    wav = out / "preview.wav"
    sf.write(str(wav), y, SR, subtype="PCM_16")
    m4a = out / "preview.m4a"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(wav), "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                    "-ar", str(SR), "-c:a", "aac", "-b:a", "160k", str(m4a)], check=True)
    return m4a


def clock(t: float) -> str:
    return f"{int(t // 60)}:{t % 60:04.1f}"


def output_directory(base: Path, lang: str, spec: dict) -> Path:
    version = spec.get('audio_version', '')
    if not isinstance(version, str) or version and not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,63}', version):
        raise ValueError('audio_version只允许64字符内的字母/数字/下划线/连字符，不能越出本期')
    return base / 'audio' / 'preview' / version / ('' if lang == 'zh' else lang)


def build(manifest: Path, lang: str | None, force_qa: bool) -> None:
    spec = json.loads(manifest.read_text(encoding="utf-8"))
    lang = lang or spec.get("lang", "zh")
    base = REPO / spec["path"]
    from tools.hotspot_review_gate import HotspotReviewGate
    HotspotReviewGate().check(base, 'pre_audio')
    HotspotReviewGate().check_speech(base, spec)
    from character_dialogue import CharacterDialogueReview
    CharacterDialogueReview(base).require_pass(spec)
    out = output_directory(base, lang, spec)
    out.mkdir(parents=True, exist_ok=True)
    takes = synthesize(spec, out, lang, force_qa)
    shots, total = layout(spec, takes)
    audio = mix(shots, total, out)
    timeline = {"version": 1, "lang": lang, "manifest": rel(manifest), "total": total,
                "note": "每镜 duration 是出视频的目标时长（整秒）；lines 的 start/end 是台词相对本镜开头的秒数，写进视频 prompt 的时间轴。",
                "shots": [{k: v for k, v in s.items() if k != "wav"} | {"lines": [{k: v for k, v in ln.items() if k != "wav"} for ln in s["lines"]]}
                          for s in shots]}
    (out / "timeline.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=1), encoding="utf-8")
    scenes = {sc["id"]: sc for sc in spec["scenes"]}
    shot_src = {(sc["id"], sh["id"]): sh for sc in spec["scenes"] for sh in sc["shots"]}
    chapters, items, cues, seen = [], [], [], set()
    for s in shots:
        if s["scene"] not in seen:
            seen.add(s["scene"])
            sc = scenes[s["scene"]]
            chapters.append({"id": s["scene"], "title": sc.get("title", s["scene"]), "t": s["start"]})
        src = shot_src[(s["scene"], s["src"])]
        said = " / ".join(f"{ln['speaker']}：{ln['text']}" for ln in s["lines"]) or "无对白"
        detail = f"本镜 {s['duration']} 秒（口播加起收需要 {s['speech_need']:.1f} 秒）"
        if s["lines"]:
            detail += "；台词起点 " + "、".join(f"{ln['start']:.1f}s" for ln in s["lines"])
        bad = [ln for ln in s["lines"] if ln["cer"] is not None and ln["cer"] > LIMIT[lang]]
        note = "；".join(filter(None, [src.get("note", ""),
                                       f"超过单条上限 {DEFAULTS['max']} 秒，出视频要拆镜" if s["over_max"] else "",
                                       f"有 {len(bad)} 句配音回听错率超标，听感仅供参考" if bad else ""]))
        item = {"t": s["start"], "end": s["start"] + s["duration"], "title": f"{s['id']} · {s['title']}", "subtitle": said,
                "chapter": s["scene"], "detail": detail, "badge": f"{s['duration']}s"}
        if src.get("image"):
            item["image"] = src["image"]
        if src.get("video"):
            item["video"] = src["video"]
        if note:
            item["note"] = note
        items.append(item)
        for ln in s["lines"]:
            cues.append({"t": round(s["start"] + ln["start"], 2), "end": round(s["start"] + ln["end"], 2), "who": ln["speaker"], "text": ln["text"]})
    over = [s["id"] for s in shots if s["over_max"]]
    preview = {
        "version": spec.get('audio_version', 'default'),
        "title": spec.get("title", base.name) + " · 音频预览",
        "tagline": "出视频前的整集听感：经 media_generation_service 按人物音色合成对白，上方为当前镜头故事板或本地示意动画；无配乐、无音效，每镜时长与台词起点是之后出视频的目标。",
        "audio": rel(audio), "duration": round(total, 2), "chapters": chapters, "items": items, "cues": cues, "lang": lang,
        "notes": [{"title": "怎么用", "items": [
            "点进度条或下面的卡片跳到那一镜；播放时大图换成当前镜头的故事板，下方显示正在说的台词。",
            f"全片 {clock(total)}，{len(shots)} 镜；每镜时长 = 起势 + 台词 + 句间停顿 + 收尾，取整秒、不少于 {DEFAULTS['min']} 秒。"
            + (f"超过 {DEFAULTS['max']} 秒要拆镜：{'、'.join(over)}。" if over else ""),
            "配音只是听感预览（AI 合成），不进成片；改台词或时长后重跑 `python tools/audio_preview.py build` 即更新。未使用本地模型生成或做ASR，需用户实际听审。",
        ]}] + spec.get("notes", []),
        "links": spec.get("links", []) + [{"label": "时间轴 timeline.json", "path": rel(out / "timeline.json")},
                                         {"label": "清单", "path": rel(manifest)},
                                         {"label": "逐句配音记录（未做本地ASR）", "path": rel(out / "lines" / "takes.json")}],
        "languages": spec.get("languages", []),
    }
    pfile = base / ("audio_preview.json" if lang == "zh" else f"audio_preview.{lang}.json")
    pfile.write_text(json.dumps(preview, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"音频预览 {clock(total)}，{len(shots)} 镜 → {rel(audio)}")
    print(f"页面：/episode-preview?path={spec['path']}&audio=1" + ("" if lang == "zh" else f"&lang={lang}"))
    if over:
        print("超过单条上限、要拆的镜头：", "、".join(over))


DIALOGUE_RE = re.compile(r"^([^（(：:]{1,40}?)\s*(?:[（(](.*?)[）)])?\s*[：:]\s*(.+)$", re.S)


def from_filming(episode: Path, lang: str) -> Path:
    """从分集主版和选包表生成整集清单，保留已配置的远程 voice_id。"""
    from tools.episode_shots import read_episode

    data = read_episode(episode, root=REPO)
    drama = episode.parents[1]
    scenes = []
    for sc in data["scenes"].values():
        shots = []
        for sh in sc["shots"]:
            lines = []
            for part in sh.get("promptDialogue") or re.split(r"\s+/\s+|\n+", sh.get("dialogue") or ""):
                m = DIALOGUE_RE.match(part.strip())
                if m:
                    lines.append({"speaker": m.group(1).strip(), "text": m.group(3).strip()})
            frame = episode / "scenes" / sc["id"] / "shots" / sh["id"] / "planning" / f"{sh['id']}_first_frame.png"
            shot = {"id": sh["productionKey"], "title": (sh.get("action") or "")[:30], "lines": lines,
                    "min": int(sh.get("duration") or DEFAULTS["min"])}
            if frame.exists():
                shot["image"] = rel(frame)
            shots.append(shot)
        scenes.append({"id": sc["id"], "title": f"{sc['id']} · {sc.get('location', '')}", "subtitle": sc.get("time", ""), "shots": shots})
    manifest = episode / "audio" / "preview_manifest.json"
    manifest.parent.mkdir(parents=True, exist_ok=True)
    old = json.loads(manifest.read_text(encoding="utf-8")) if manifest.exists() else {}
    spec = {"title": f"{drama.name} {episode.name}", "path": rel(episode), "lang": lang,
            "voices": old.get("voices", {}), "scenes": scenes}
    manifest.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
    speakers = {ln["speaker"] for sc in scenes for sh in sc["shots"] for ln in sh["lines"]}
    missing = sorted(name for name in speakers
                     if not str((spec["voices"].get(name) or spec["voices"].get("*") or {}).get("voice_id", "")).strip())
    if missing:
        raise SystemExit(f"清单已写 {rel(manifest)}；请从媒体服务目录选择远程音色并补 voice_id：{'、'.join(missing)}")
    return manifest


def main() -> None:
    ap = argparse.ArgumentParser(description="整集音频预览（媒体服务远程配音，出视频前审听感与时长）")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build"); b.add_argument("manifest"); b.add_argument("--lang"); b.add_argument("--force-qa", action="store_true")
    f = sub.add_parser("from-filming"); f.add_argument("episode"); f.add_argument("--lang", default="en")
    a = ap.parse_args()
    if a.cmd == "build":
        build(Path(a.manifest).resolve(), a.lang, a.force_qa)
    else:
        m = from_filming(Path(a.episode).resolve(), a.lang)
        build(m, a.lang, False)


if __name__ == "__main__":
    main()
