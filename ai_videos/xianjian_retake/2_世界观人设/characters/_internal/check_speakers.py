"""核对本剧实机、补采、分镜与台词表中的说话人。只读，不发起外部请求。"""
from collections import Counter
import json
from pathlib import Path
import re
import subprocess

project = Path(__file__).resolve().parents[3]
root = project.parents[1]
world = project / "2_世界观人设"

def read(path):
    return json.loads(path.read_text(encoding="utf8"))

def main():
    book = read(world / "_internal/continuity.json")
    cards = {c["name"]: c for g in book["groups"] if g.get("kind") == "characters" for c in g["cards"]}
    game, scout, board, cues = (Counter() for _ in range(4))
    for f in (project / "0_research/game_capture/_internal").glob("G*/r*/manifest.json"):
        game.update(i["speaker"] for i in read(f)["items"] if i.get("speaker") not in (None, "", "未署名"))
    for f in (world / "_internal").rglob("scout/record.json"):
        if read(f).get("speaker"):
            scout[read(f)["speaker"]] += 1
    for ep in (project / "episodes").glob("ep*"):
        if (ep / "audio_preview.json").is_file():
            cues.update(x["who"] for x in read(ep / "audio_preview.json")["cues"] if x.get("who"))
        for f in ep.glob("scenes/s*/board/scene_board.json"):
            for panel in read(f)["panels"]:
                for line in (panel.get("dialogue") or "").splitlines():
                    match = re.match(r"^\s*([^（(：:]+?)(?:[（(][^）)]*[）)])?\s*[：:]", line)
                    if match:
                        board[match[1].strip()] += 1
                    elif line.strip():
                        raise SystemExit(f"{f} 需要核对署名 {line}")
    speakers = set(game) | set(scout) | set(board) | set(cues) | {n for n,c in cards.items() if c.get("lines")}
    bad = []
    for name in sorted(speakers):
        c = cards.get(name, {})
        tests = ([c["audition"]] if c.get("audition") else []) + c.get("trials", {}).get("takes", [])
        print(name, f"实机 {game[name]} 补采 {scout[name]} 分镜 {board[name]} 对白 {cues[name]} 试镜 {len(tests)}")
        if not tests or board[name] != cues[name]:
            bad.append(name)
        for test in tests:
            src = (root / test["path"]).resolve()
            if not src.is_relative_to(project) or not src.is_file() or not test.get("model","").lower().startswith("seedance"):
                bad.append(test["path"])
                continue
            streams = json.loads(subprocess.check_output([
                "ffprobe","-v","error","-show_streams","-of","json",str(src)
            ]))["streams"]
            v = next((x for x in streams if x["codec_type"] == "video"), None)
            a = next((x for x in streams if x["codec_type"] == "audio"), None)
            if (not v or not a or 16 * v["width"] != 9 * v["height"] or
                    any(abs(float(s["duration"]) - test["seconds"]) > .25 for s in (v, a))):
                bad.append(test["path"])
    if bad or not speakers:
        raise SystemExit("待补试镜或核对对白 " + ", ".join(bad))

if __name__ == "__main__":
    main()
