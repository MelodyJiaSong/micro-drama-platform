from pathlib import Path
import json
import subprocess

ROOT = Path(__file__).resolve().parents[1]
TOPIC = ROOT.parent.parent / "02_topic/t07_shenzhou23_return"
M03 = TOPIC / "assets/source/01_crew_rotation/shenzhou23_landing_bilibili.mp4"
BOARD = json.loads((ROOT / "storyboard.json").read_text(encoding="utf-8"))

def durations(lang):
    path = ROOT / ("timeline.en.json" if lang == "en" else "timeline.json")
    if path.is_file():
        data = json.loads(path.read_text(encoding="utf-8"))
        return {key: float(value["duration"]) for key, value in data["segments"].items()}
    return {shot["key"]: float(shot["duration"]) for shot in BOARD["shots"]}

def run(lang):
    for shot in BOARD["shots"]:
        key = shot["key"]
        duration = durations(lang)[key]
        target = ROOT / ("renders/en" if lang == "en" else "renders") / f"{key}.mp4"
        target.parent.mkdir(parents=True, exist_ok=True)
        if key == "s1":
            vf = "[0:v]crop=1278:600:0:0,split=2[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=28[bg];[b]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,format=yuv420p"
            cmd = ["ffmpeg", "-y", "-ss", "830", "-t", str(duration), "-i", str(M03), "-filter_complex", vf, "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-an", str(target)]
        else:
            image = ROOT / "previews/design" / lang / f"{key}.png"
            frames = max(1, round(duration * 20))
            vf = f"zoompan=z='min(zoom+0.0005,1.035)':d={frames}:s=1080x1920:fps=20,format=yuv420p"
            cmd = ["ffmpeg", "-y", "-loop", "1", "-i", str(image), "-vf", vf, "-t", str(duration), "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-an", str(target)]
        subprocess.run(cmd, check=True)
        print(f"{lang} {key} {duration:.3f}s -> {target}", flush=True)

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--lang", choices=["zh", "en"], default="zh")
    args = parser.parse_args()
    run(args.lang)
