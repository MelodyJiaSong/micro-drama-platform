from pathlib import Path
import argparse
import json
import subprocess
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
TOPIC = ROOT.parent.parent / "02_topic/t07_shenzhou23_return"
LANDING = TOPIC / "assets/source/01_crew_rotation/shenzhou23_landing_bilibili.mp4"
M12 = (TOPIC / "assets/source/02_joint_experiments/shenzhou24_emergency_training.jpg").as_uri()
M13 = (TOPIC / "assets/source/02_joint_experiments/zeeshan_station_training.jpg").as_uri()


def stage_script(key: str, lang: str, stage: int) -> str:
    lines = {
        "zh": {
            "s4": ["回收 → 比较 → 数据<b>结论未知</b>", "暴露近一年 → 回收检验 → <b>结论未知</b>"],
            "s5": ["近一年回收检验 → <b>不说已经修复</b>"],
            "s7": ["回收", "回收 → 比较", "回收 → 比较 → 数据<b>结论未知</b>"],
        },
        "en": {
            "s4": ["One year → Recovery → <b>Unknown</b>"],
            "s5": ["Nearly a year → Inspect → <b>Not proven healed</b>"],
            "s7": ["Recover", "Recover → Compare", "Recover → Compare → Data<b>Verdict unknown</b>"],
        },
    }
    return f"""
    (() => {{
      const stage = {stage};
      const captionLines = document.querySelectorAll('.caption p')[0].innerHTML.split('<br>');
      document.querySelectorAll('.caption p')[0].innerHTML = captionLines.map((line, i) => `<span class="info-line" style="display:block;color:${{i === Math.min(stage, captionLines.length - 1) ? '#63d4ff' : '#d7e5ef'}}">${{line}}</span>`).join('');
      const extra = document.createElement('style');
      extra.textContent = `.media, .card, .strip, .statement .line {{ transition:none; }} .media img {{ transform-origin:center; }}
        .media {{ left:20px; right:20px; top:100px; height:1160px; }}
        .source {{ bottom:24px; font-size:20px; white-space:nowrap; }}
        .source br {{ display:none; }} .source .tag {{ padding:6px 10px; }}`;
      document.head.appendChild(extra);
      if ('{key}' === 's2') {{
        const image = document.querySelector('.media img');
        image.style.transform = `scale(${{1 + stage * 0.025}}) translateX(${{stage * -5}}px)`;
        document.querySelector('.media').style.borderColor = stage ? '#63d4ff' : '#244158';
      }}
      if ('{key}' === 's3') {{
        const media = document.querySelector('.media');
        media.classList.remove('two');
        media.innerHTML = `<img src="${{stage === 0 ? '{M13}' : '{M12}'}}" style="object-position:${{stage === 0 ? '50% 50%' : stage === 1 ? '48% 50%' : '55% 50%'}};transform:scale(${{1 + stage * 0.025}})">`;
        media.style.borderColor = stage === 1 ? '#63d4ff' : '#244158';
      }}
      if ('{key}' === 's6') {{
        const rows = document.querySelectorAll('.statement .line');
        rows[1].style.display = stage === 0 ? 'none' : 'block';
        rows[0].style.opacity = stage === 0 ? '1' : '0.68';
        rows[1].style.borderLeftWidth = stage === 1 ? '14px' : '8px';
        document.querySelector('.media img').style.transform = `scale(${{1 + stage * 0.025}}) translateX(${{stage * 5}}px)`;
      }}
      if ('{key}' === 's7') {{
        document.querySelector('.media img').style.transform = `scale(${{1 + stage * 0.025}}) translateX(${{stage * -5}}px)`;
        document.querySelector('.caption').style.opacity = stage === 2 ? '1' : '0.88';
      }}
    }})()
    """


def render_frames(lang: str, key: str, outdir: Path) -> list[Path]:
    html_path = ROOT / "scenes" / f"{key}.{lang}.html"
    content = html_path.read_text(encoding="utf-8").replace(" · 78s", " · 89s")
    html_path.write_text(content, encoding="utf-8")
    paths = [outdir / f"{key}_{stage}.png" for stage in range(3)]
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, executable_path="C:/Program Files/Google/Chrome/Application/chrome.exe")
        page = browser.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        for stage, path in enumerate(paths):
            page.goto(html_path.as_uri(), wait_until="load")
            page.evaluate(stage_script(key, lang, stage))
            page.screenshot(path=str(path), full_page=True)
        browser.close()
    return paths


def render_video(lang: str, key: str, duration: float, frames: list[Path]) -> Path:
    target = ROOT / ("renders/en" if lang == "en" else "renders") / f"{key}.mp4"
    target.parent.mkdir(parents=True, exist_ok=True)
    first_cut = round(duration * (0.42 if key == "s3" else 0.34), 3)
    second_cut = round(duration * (0.68 if key == "s3" else 0.70), 3)
    lengths = [first_cut + 0.6, second_cut - first_cut + 0.6, duration - second_cut]
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    for path, length in zip(frames, lengths):
        cmd += ["-loop", "1", "-framerate", "20", "-t", f"{length:.3f}", "-i", str(path)]
    transition = "wipeleft" if key == "s3" else "fade"
    filters = ";".join(f"[{i}:v]fps=20,format=yuv420p[v{i}]" for i in range(3))
    filters += f";[v0][v1]xfade=transition={transition}:duration=0.6:offset={first_cut:.3f}[x1]"
    filters += f";[x1][v2]xfade=transition=fade:duration=0.6:offset={second_cut:.3f}[x2]"
    cmd += ["-filter_complex", filters, "-map", "[x2]", "-t", f"{duration:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-an", str(target)]
    subprocess.run(cmd, check=True)
    return target


def render_generated(lang: str, key: str, duration: float) -> Path:
    clips = [ROOT / "renders/seedance" / f"{key}{suffix}.mp4" for suffix in ("a", "b")]
    missing = [str(path) for path in clips if not path.is_file()]
    if missing:
        raise FileNotFoundError(f"缺少Seedance镜头：{missing}")
    base = ROOT / "_internal/motion_frames" / lang / f"{key}_0.png"
    target = ROOT / ("renders/en" if lang == "en" else "renders") / f"{key}.mp4"
    target.parent.mkdir(parents=True, exist_ok=True)
    half = duration / 2
    first = f"[1:v]trim=duration={half:.3f},setpts=PTS-STARTPTS,scale=1040:1160:force_original_aspect_ratio=increase,crop=1040:1160,fps=30,setsar=1[a];"
    if key == "s4":
        second = (
            "[2:v]split=2[b0][b1];"
            "[b0]trim=start=0:end=1.8,setpts=PTS-STARTPTS[be];"
            "[b1]trim=start=5.2:end=7.042,setpts=PTS-STARTPTS[bl];"
            f"[be][bl]concat=n=2:v=1:a=0,setpts=PTS*{half / 3.642:.8f},trim=duration={half:.3f},setpts=PTS-STARTPTS,"
            "scale=1040:1160:force_original_aspect_ratio=increase,crop=1040:1160,fps=30,setsar=1[b];"
        )
    else:
        second = f"[2:v]trim=duration={half:.3f},setpts=PTS-STARTPTS,scale=1040:1160:force_original_aspect_ratio=increase,crop=1040:1160,fps=30,setsar=1[b];"
    if key == "s4":
        filters = (f"[1:v]setpts=PTS*{duration / 7.042:.8f},trim=duration={duration:.3f},setpts=PTS-STARTPTS,"
                   "scale=1040:1160:force_original_aspect_ratio=increase,crop=1040:1160,fps=30,setsar=1,"
                   "tpad=stop_mode=clone:stop_duration=0.2[sim];[0:v][sim]overlay=20:100:shortest=1,format=yuv420p[v]")
    else:
        filters = first + second + "[a][b]concat=n=2:v=1:a=0,tpad=stop_mode=clone:stop_duration=0.2[sim];[0:v][sim]overlay=20:100:shortest=1,format=yuv420p[v]"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(base), "-i", str(clips[0]), "-i", str(clips[1]),
           "-filter_complex", filters, "-map", "[v]", "-t", f"{duration:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-an", str(target)]
    subprocess.run(cmd, check=True)
    return target


def render_return_source(lang: str, key: str, duration: float) -> Path:
    base = ROOT / "_internal/motion_frames" / lang / f"{key}_0.png"
    target = ROOT / ("renders/en" if lang == "en" else "renders") / f"{key}.mp4"
    start = {"s2": 115, "s3": 125, "s6": 960, "s7": 850}[key]
    filters = [
        "[1:v]scale=1040:1160:force_original_aspect_ratio=decrease,pad=1040:1160:(ow-iw)/2:(oh-ih)/2:color=0x07111f,fps=30,setsar=1[ret]",
        "[0:v][ret]overlay=20:100:shortest=1" + (":enable='gte(t,3)'" if key == "s3" else "") + "[base]",
    ]
    current = "base"

    def text(value: str, size: int, x: str, y: str, color: str, enable: str = "") -> None:
        nonlocal current
        label = f"txt{len(filters)}"
        condition = f":enable='{enable}'" if enable else ""
        filters.append(f"[{current}]drawtext=fontfile='C\\:/Windows/Fonts/msyh.ttc':text='{value}':fontsize={size}:"
                       f"fontcolor={color}:x={x}:y={y}{condition}[{label}]")
        current = label

    if key == "s6":
        first, second = (("各项既定任务圆满完成", "实验任务成功") if lang == "zh" else
                         ("All assigned tasks completed", "Experiment mission success"))
        for i, value in enumerate((first, second)):
            y = 890 + i * 140
            enable = f"gte(t,{duration * 0.4:.3f})" if i else ""
            label = f"box{i}"
            filters.append(f"[{current}]drawbox=x=100:y={y}:w=880:h=120:color=0x30230e@0.88:t=fill"
                           + (f":enable='{enable}'" if enable else "") + f"[{label}]")
            current = label
            text(value, 42, "130", str(y + 34), "0xfff0c2", enable)
    if key == "s7":
        start_end = duration - 2
        filters.append(f"[{current}]drawbox=x=0:y=0:w=1080:h=1920:color=0x07111f:t=fill:enable='gte(t,{start_end:.3f})'[endcard]")
        current = "endcard"
        first, second = (("祝贺神舟二十三号", "祝贺中巴合作 · 欢迎回家") if lang == "zh" else
                         ("Congratulations, Shenzhou 23", "Well done, and welcome home!"))
        text(first, 68 if lang == "zh" else 58, "(w-text_w)/2", "790", "0xffe08a", f"gte(t,{start_end:.3f})")
        text(second, 46 if lang == "zh" else 44, "(w-text_w)/2", "940", "0xf3f7fb", f"gte(t,{start_end:.3f})")
    filters.append(f"[{current}]format=yuv420p[v]")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(base), "-ss", str(start), "-i", str(LANDING),
           "-filter_complex", ";".join(filters), "-map", "[v]", "-t", f"{duration:.3f}",
           "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-an", str(target)]
    subprocess.run(cmd, check=True)
    return target


def run(lang: str) -> None:
    timeline = json.loads((ROOT / ("timeline.en.json" if lang == "en" else "timeline.json")).read_text(encoding="utf-8"))
    outdir = ROOT / "_internal/motion_frames" / lang
    outdir.mkdir(parents=True, exist_ok=True)
    for key, segment in timeline["segments"].items():
        if key == "s1":
            continue
        duration = float(segment["duration"])
        frames = render_frames(lang, key, outdir)
        if key in {"s4", "s5"}:
            target = render_generated(lang, key, duration)
        elif key in {"s2", "s3", "s6", "s7"}:
            target = render_return_source(lang, key, duration)
        else:
            target = render_video(lang, key, duration, frames)
        print(f"{lang} {key} {duration:.3f}s -> {target}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--lang", choices=["zh", "en"], default="zh")
    run(parser.parse_args().lang)
