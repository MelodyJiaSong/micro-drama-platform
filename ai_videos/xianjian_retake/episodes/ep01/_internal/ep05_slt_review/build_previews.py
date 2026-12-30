import copy
import hashlib
import json
import math
import subprocess
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[6]
EP = ROOT / "ai_videos/xianjian_retake/episodes/ep01"
FRAMES_DIR = EP / "previews/ep05_shilipo_temple_v1/_internal/frames"
WORK = EP / "_internal/ep05_slt_review"
COMBINED_DIR = EP / "previews/ep05_shilipo_temple_v1"
FPS = 24
W, H = 1280, 720
FONT_PATH = "C:/Windows/Fonts/msyh.ttc"


def rel(p: Path) -> str:
    return p.relative_to(ROOT).as_posix()


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def wrap_cn(text: str, max_chars: int = 23) -> list[str]:
    lines, cur = [], ""
    for ch in text:
        if ch == "\n":
            lines.append(cur)
            cur = ""
            continue
        cur += ch
        if len(cur) >= max_chars:
            lines.append(cur)
            cur = ""
    if cur:
        lines.append(cur)
    return lines


def make_card_image(src: Path, subtitle: str, out_path: Path) -> None:
    im = Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS)
    if subtitle.strip():
        draw = ImageDraw.Draw(im, "RGBA")
        font = ImageFont.truetype(FONT_PATH, 32)
        clean = subtitle.replace("　", "  ")
        lines = []
        for seg in clean.split("  "):
            lines.extend(wrap_cn(seg, 22))
        line_h = 44
        box_h = len(lines) * line_h + 24
        y0 = H - box_h - 42
        draw.rounded_rectangle([40, y0, W - 40, H - 42], radius=10, fill=(0, 0, 0, 135))
        y = y0 + 12
        for ln in lines:
            bbox = draw.textbbox((0, 0), ln, font=font)
            tw = bbox[2] - bbox[0]
            draw.text(((W - tw) / 2, y), ln, font=font, fill=(255, 255, 255, 255))
            y += line_h
    out_path.parent.mkdir(parents=True, exist_ok=True)
    im.save(out_path, "PNG")


def read_wav_mono(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as w:
        raw = w.readframes(w.getnframes())
    return np.frombuffer(raw, dtype=np.int16)


def render_segment(video_path: Path, cards: list[Path], frame_counts: list[int], pcm: np.ndarray, duration: float) -> None:
    import os
    import tempfile
    video_path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(suffix=".wav", dir=WORK)
    os.close(fd)
    wav_tmp = Path(tmp_name)
    try:
        with wave.open(str(wav_tmp), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(24000)
            w.writeframes(pcm.tobytes())
        cmd = [
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
            "-i", str(wav_tmp),
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "1",
            "-t", f"{duration:.6f}", "-movflags", "+faststart", str(video_path),
        ]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        try:
            for card, count in zip(cards, frame_counts):
                with Image.open(card) as im:
                    data = np.asarray(im.convert("RGB"))
                proc.stdin.write(data.tobytes() * count)
            proc.stdin.close()
            rc = proc.wait()
        except Exception:
            proc.kill()
            raise
        if rc != 0:
            raise RuntimeError(f"ffmpeg failed {rc}: {video_path}")
    finally:
        wav_tmp.unlink(missing_ok=True)


def build_scene_items(scene_idx: int) -> tuple[list[dict], str, float, Path, dict, list[int]]:
    key = f"ep05_s{scene_idx}"
    data = json.loads((EP / "previews" / f"local_{key}" / "audio_preview.json").read_text(encoding="utf-8-sig"))
    items_in = data["items"]
    groups = data["seedance"]["groups"]
    by_shot = {g["id"].rsplit("_", 1)[-1]: g for g in groups}
    # group ids are ep05_s6_st1 etc -> match by productionKey from scene_assets order instead
    sa = json.loads((EP / "_internal/scene_assets.json").read_text(encoding="utf-8-sig"))["scenes"][key]
    gmap = {g["id"]: g for g in groups}

    times = [0.0]
    for it in items_in:
        times.append(round(times[-1] + (it["end"] - it["t"]), 6))
    bframes = [round(t * FPS) for t in times]
    bframes[-1] = max(bframes[-1], bframes[-2] + 1)
    items_out, cards, counts = [], [], []
    for idx, (it, b0, b1) in enumerate(zip(items_in, bframes[:-1], bframes[1:])):
        st = it["shot"]
        img_src = FRAMES_DIR / f"{key}_{st}.png"
        card_path = WORK / "cards" / f"{key}_{st}.png"
        make_card_image(img_src, it.get("subtitle", ""), card_path)
        items_out.append({
            "t": round(b0 / FPS, 6),
            "end": round(b1 / FPS, 6),
            "chapter": f"s{scene_idx}",
            "shot": st,
            "key": it.get("key", f"s{scene_idx}_{st}"),
            "title": it.get("title", st),
            "detail": it.get("detail", ""),
            "note": it.get("detail", ""),
            "subtitle": it.get("subtitle", ""),
            "badge": ("十里坡 · 分镜预览" if scene_idx <= 4 or scene_idx == 8 else "山神庙 · 分镜预览"),
            "image": rel(img_src),
            "referenceUse": "preview-only",
        })
        cards.append(card_path)
        counts.append(b1 - b0)
    pcm = read_wav_mono(Path(data["audio"]))
    dur = round(bframes[-1] / FPS, 6)
    return items_out, f"s{scene_idx}", dur, Path(data["audio"]), data["seedance"], counts, cards, pcm


def common_plan_meta(plan: dict, video_sha: str) -> dict:
    p = copy.deepcopy(plan)
    p["cutSha256"] = video_sha
    return p


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    scene_payloads = []
    for i in range(1, 9):
        scene_payloads.append(build_scene_items(i))

    # Asset review link
    review_rel = rel(WORK / "asset_review.md")
    img_manifest_rel = rel(WORK / "image_review.json")

    scene_dirs = []
    for i, sp in enumerate(scene_payloads, 1):
        items, ch_id, dur, wav_path, plan, counts, cards, pcm = sp
        sdir = EP / "previews" / f"ep05_slt_s{i}_v1"
        (sdir / "_internal").mkdir(parents=True, exist_ok=True)
        target_n = round(dur * 24000)
        arr = pcm[:target_n]
        if len(arr) < target_n:
            arr = np.concatenate([arr, np.zeros(target_n - len(arr), dtype=np.int16)])
        pcm = arr
        vpath = sdir / "scene.mp4"
        render_segment(vpath, cards, counts, pcm, dur)
        vsha = sha256(vpath)
        merged_vu = copy.deepcopy(plan.get("visualUsage", {}))
        for it in items:
            p = ROOT / it["image"]
            merged_vu[rel(p)] = {"kind": "image", "sha256": sha256(p), "referenceUse": "preview-only", "purpose": "board"}
        out_plan = common_plan_meta(plan, vsha)
        out_plan["visualUsage"] = merged_vu
        title = json.loads((EP / "_internal/scene_assets.json").read_text(encoding="utf-8-sig"))["scenes"][f"ep05_s{i}"]["title"]
        scene_dirs.append((i, sdir, title, dur, vsha))
        doc = {
            "version": f"ep05_s{i}_slt_v1",
            "part": "ep05",
            "lang": "zh",
            "title": f"EP05 S{i} · {title} · 十里坡/山神庙新预览 v1",
            "eyebrow": "新分镜审看（ElevenLabs 分镜图 + 现有同步声轨）",
            "tagline": "仅预览候选，未出片，未过正式生成闸门",
            "duration": dur,
            "sha256": vsha,
            "video": rel(vpath),
            "editVersion": "ep05_slt_v1",
            "chapters": [{"id": f"s{i}", "title": f"S{i} · {title}", "t": 0.0}],
            "items": items,
            "notes": [
                {
                    "title": "审看范围与状态",
                    "items": [
                        "本页为单场预览：新画面为 ElevenLabs 生成的写实分镜图（2048×1152），仅作 preview-only 审看，不是拟上传生成参考。",
                        "声音复用现有同步音轨 source.wav，已烧录字幕；未重新配音。",
                        "未过正式生成放行（preview_handoff）：环境包未验收、逐镜仍绑旧母图裁切、武打缺同实例 Unity 视频绑定。详见说明文件。",
                    ],
                }
            ],
            "links": [
                {"label": "资产复核与编排说明", "path": review_rel},
                {"label": "逐图审看记录 JSON", "path": img_manifest_rel},
            ],
            "navigation": [],
            "seedance": out_plan,
        }
        (sdir / "preview.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Combined preview
    global_items = []
    global_chapters = []
    global_cards, global_counts = [], []
    merged_vu = {}
    all_groups = []
    total_pcm_len = 0
    pcm_parts = []
    frame_offset = 0
    for idx, (items, ch_id, dur, wav_path, plan, counts, cards, pcm) in enumerate(scene_payloads, 1):
        scene_offset_t = round(frame_offset / FPS, 6)
        title = json.loads((EP / "_internal/scene_assets.json").read_text(encoding="utf-8-sig"))["scenes"][f"ep05_s{idx}"]["title"]
        global_chapters.append({"id": ch_id, "title": f"S{idx} · {title}", "t": scene_offset_t})
        for it in items:
            gi = copy.deepcopy(it)
            gi["t"] = round(scene_offset_t + it["t"], 6)
            gi["end"] = round(scene_offset_t + it["end"], 6)
            global_items.append(gi)
            p = ROOT / gi["image"]
            merged_vu[rel(p)] = {"kind": "image", "sha256": sha256(p), "referenceUse": "preview-only", "purpose": "board"}
        global_cards.extend(cards)
        global_counts.extend(counts)
        pcm_parts.append((int(round(scene_offset_t * 24000)), pcm))
        frame_offset += sum(counts)

    # fix group shot item numbers in exact timeline order (1 group per shot in these packages)
    flat_groups = []
    gi_pos = 0
    for idx, sp in enumerate(scene_payloads, 1):
        plan = sp[4]
        for g in plan["groups"]:
            gg = copy.deepcopy(g)
            gi_pos += 1
            gg["shots"][0]["item"] = gi_pos
            flat_groups.append(gg)

    total_dur = round(frame_offset / FPS, 6)
    total_samples = round(total_dur * 24000)
    mix = np.zeros(total_samples + 24000, dtype=np.int32)
    for start_sample, pcm in pcm_parts:
        n = min(len(pcm), total_samples + 24000 - start_sample)
        mix[start_sample:start_sample + n] += pcm[:n].astype(np.int32)
    mix = np.clip(mix[:total_samples], -32768, 32767).astype(np.int16)
    comb_v = COMBINED_DIR / "ep05_shilipo_temple_v1.mp4"
    render_segment(comb_v, global_cards, global_counts, mix, total_dur)
    comb_sha = sha256(comb_v)
    for gg, plan_src in zip(flat_groups, [s[4] for s in scene_payloads for _ in s[4]["groups"]]):
        for k, v in plan_src.get("visualUsage", {}).items():
            merged_vu[k] = v

    nav = [{"label": f"本场 S{i} 预览", "href": f"/episode-preview?path={rel(sdir)}"} for i, sdir, _, _, _ in scene_dirs]
    comb_doc = {
        "version": "ep05_shilipo_temple_v1",
        "part": "ep05",
        "lang": "zh",
        "title": "EP05 十里坡与山神庙 · 新分镜连续预览 v1",
        "eyebrow": "聚焦十里坡与山神庙 · S1–S8 连看（主版选包 S53–S60 范围）",
        "tagline": "粗剪审看候选 · 未锁片 · 未过正式出片闸门",
        "duration": total_dur,
        "sha256": comb_sha,
        "video": rel(comb_v),
        "editVersion": "ep05_slt_v1",
        "chapters": global_chapters,
        "items": global_items,
        "notes": [
            {
                "title": "本次编排说明",
                "items": [
                    "范围：主版 ep05_s1–ep05_s8（源 S53–S60）十里坡山径 10 镜 + 山神庙外坪 10 镜，共 8 场 20 镜；不含 S9–S14 密道与客栈卧房段。",
                    "画面：20 张 ElevenLabs（gpt-image-2.5-sunburst, high, 2K）新分镜图，参考 m08 十里坡/山神庙高清环境图、李逍遥 X48B、醉道士 J43、白苗使者卡与道具原件；分镜图全部标 preview-only，仅供审看，不上传给视频模型。",
                    "声音：复用现有 S53–S60 同步音轨 source.wav 并逐镜对齐烧录字幕，未新录配音。",
                ],
            },
            {
                "title": "未完成与放行阻断（如实列出）",
                "items": [
                    "环境包 hill / temple 尚未通过实机复走独立复核与外观空间验收；镜头选包仍绑旧 bg67/庙母图的裁切图，未换 m08 独立写实机位背景。",
                    "S2 st1/st2、S6 st4/st5 武打镜未绑定同实例 Unity 动作参考视频；c36 白苗使者人物包未过三项复核；人物造型包缺用户本人签批。",
                    "主版 promptSpec 仍有文案错位：S8 残留岸线/泊舟/余杭水岸，庙外场套室内词左柱/供案，S7 st2 站位多排了醉道士（本页画面已按正确剧情画，Seedance 资料模式显示的是原候选 Prompt 原文，供对照修改）。",
                    "preview_handoff.py 正式放行核验未通过；未锁片、未做独立 episode 审查，也未提交任何视频生成。",
                ],
            },
        ],
        "links": [
            {"label": "资产复核与编排说明", "path": review_rel},
            {"label": "逐图审看记录 JSON", "path": img_manifest_rel},
        ],
        "navigation": nav,
        "seedance": {
            "schemaVersion": "seedance-inputs/v1",
            "model": "Seedance 2.5",
            "format": "16:9 · 720p",
            "cutSha256": comb_sha,
            "groups": flat_groups,
            "visualUsage": merged_vu,
        },
    }
    (COMBINED_DIR / "preview.json").write_text(json.dumps(comb_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Add cross-links to each scene preview to combined and neighbours
    comb_url = f"/episode-preview?path={rel(COMBINED_DIR)}"
    for idx, (i, sdir, title, dur, vsha) in enumerate(scene_dirs):
        p = sdir / "preview.json"
        d = json.loads(p.read_text(encoding="utf-8"))
        links = [{"label": "返回十里坡山神庙总预览", "href": comb_url}]
        if idx > 0:
            pi, psdir = scene_dirs[idx - 1][0], scene_dirs[idx - 1][1]
            links.append({"label": f"上一场 S{pi}", "href": f"/episode-preview?path={rel(psdir)}"})
        if idx < len(scene_dirs) - 1:
            ni, nsdir = scene_dirs[idx + 1][0], scene_dirs[idx + 1][1]
            links.append({"label": f"下一场 S{ni}", "href": f"/episode-preview?path={rel(nsdir)}"})
        d["navigation"] = links
        p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    summary = {
        "combined": {"dir": rel(COMBINED_DIR), "video_sha": comb_sha, "duration": total_dur, "items": len(global_items)},
        "scenes": [{"i": i, "dir": rel(sdir), "title": t, "duration": round(dur, 3), "video_sha": vsha} for i, sdir, t, dur, vsha in scene_dirs],
    }
    (WORK / "preview_build_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
