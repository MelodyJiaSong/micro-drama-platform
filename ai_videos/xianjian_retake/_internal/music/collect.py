"""Rebuild review sources from recorded music channels only. Preserve choices and arrangements."""
import hashlib
import json
import re
import wave
from array import array
from collections import defaultdict
from urllib.parse import urlsplit, parse_qs
from pathlib import Path

HERE = Path(__file__).resolve().parent
DRAMA = HERE.parents[1]
ROOT = DRAMA.parents[1]
GAME = DRAMA / "0_research/game_capture/_internal"
BOARD = DRAMA / "episodes/ep01/storyboard/storyboard.json"
NAV = next(DRAMA.glob("2_*/_internal/review_navigation.json"))


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rel(path):
    return path.relative_to(ROOT).as_posix()


def events(folder):
    assert (folder / "format.txt").read_text().split()[:2] == ["44100", "2"]
    end = round((folder / "music.pcm").stat().st_size / 176.4)
    rows = [line.split("\t") for line in (folder / "events.tsv").read_text().splitlines()]
    changes = [(int(a[0]), int(a[6])) for a in rows if a[5] == "music"]
    loops = [(int(a[7]), int(a[6])) for a in rows if a[5] == "loop"]
    spans = []
    for (t, k), (u, _) in zip(changes, changes[1:] + [(end, 0)]):
        if u <= t:
            continue
        bounds = [b for b, x in loops if k == x and t < b <= u]
        spans.append((t, u, k, bounds))
    return spans


def extract(k, candidates):
    # The loop event's audio clock is more precise than the game frame timestamp.
    loop, _, folder, start, end = max(candidates)
    source = folder / "music.pcm"
    with source.open("rb") as f:
        f.seek(round(start * 44.1) * 4)
        data = f.read((round(end * 44.1) - round(start * 44.1)) * 4)
    assert data and any(data), k
    dest = HERE / "original" / f"{k:03}.wav"
    dest.parent.mkdir(exist_ok=True)
    with wave.open(str(dest.with_suffix(".tmp")), "wb") as out:
        out.setparams((2, 2, 44100, 0, "NONE", ""))
        out.writeframes(data)
    dest.with_suffix(".tmp").replace(dest)
    samples = array("h", data)
    size = len(samples) // 112
    peaks = [max(map(abs, samples[i*size:(i+1)*size:8])) for i in range(112)]
    return dict(id=k, loop=loop, start=start, end=end, source=rel(source),
                peaks=[round(100 * n/max(peaks)) for n in peaks],
                file=rel(dest), sha256=sha(dest))


def main():
    captures = {p.parent: events(p.parent) for p in sorted(GAME.rglob("music.pcm"))}
    candidates = defaultdict(list)
    for folder, spans in captures.items():
        for t, u, k, bounds in spans:
            if k:
                if bounds:
                    a, b = ([t] + bounds)[:2] if len(bounds) == 1 else bounds[:2]
                    candidates[k].append((True, (len(bounds) > 1, b-a), folder, a, b))
                else:
                    candidates[k].append((False, (False, u-t), folder, t, u))
    tracks = [extract(k, v) for k, v in sorted(candidates.items())]
    parts = {r["id"]: r["part"] for r in read(NAV)["scenePreviews"] if re.fullmatch("s[0-9]+", r["id"])}
    scenes = []
    for game in read(GAME / "index.json")["scenes"]:
        gid = game["id"]
        for path in sorted((GAME / gid).glob("r*/evidence.json")):
            evidence = read(path)
            batch = path.parent.name
            if "take" in evidence:
                take = evidence["take"]
                assert take["id"] == gid
                base, end = take["start"], take["end"]
            elif "time_origin" in evidence:
                base = evidence["time_origin"]
                end = base + next(i["end_ms"] for i in read(path.parent / "manifest.json")["items"] if i["category"] == "record")
            else:
                base, end = 0, captures[path.parent/"raw"][-1][1]
            folder = ROOT / evidence["source"] if "source" in evidence else path.parent / "raw"
            cues = [dict(start=max(a-base, 0), end=min(b, end)-base, track=k)
                    for a, b, k, _ in captures[folder] if a < end and b > base]
            if "music" in evidence:
                recorded = {c["time"]: c["track"] for c in evidence["music"] if c["time"] < end-base}
                assert recorded == {c["start"]: c["track"] for c in cues}, (gid, recorded, cues)
            scenes.append(dict(game=gid, batch=batch, title=game["title"], place=game["place"], cues=cues))
    for s in read(BOARD)["scenes"]:
        refs = set()
        for shot in s["shots"]:
            for link in shot.get("sourceLinks", []):
                params = parse_qs(urlsplit(link["url"]).query)
                if "scene" in params and "item" in params and params["scene"][0].startswith("G"):
                    refs.add((params["scene"][0], params["item"][0].split("/")[0]))
        # S14 borrows a market view. S2 has separate surveys for street and kitchen.
        if s["id"] == "s14":
            refs.discard(("G002","r03"))
        if s["id"] == "s2":
            refs -= {("G002","r02"), ("G002","r03")}
        (gid, batch), = refs
        scene, = [r for r in scenes if (r["game"], r["batch"]) == (gid, batch)]
        scene.update(episode=parts[s["id"]], scene=s["id"])
        if gid == "G002":
            assert "r03%2Frope" in str(s["shots"][0])
            rope, = [a for a in read(GAME/gid/"r03/manifest.json")["items"] if a["id"] == "rope"]
            # The opening street shot comes from a separate, later survey.
            street = next(r for r in scenes if r["game"] == gid and r["batch"] == "r03")
            cue, = [c for c in street["cues"] if c["start"] <= rope["at_ms"] < c["end"]]
            scene["cues"].insert(0, dict(cue, batch="r03", shot="st1"))
    assert len(parts) == len([r for r in scenes if "episode" in r])
    catalog = dict(inputs={rel(BOARD): sha(BOARD)}, navigation=rel(NAV), tracks=tracks, scenes=scenes)
    tmp = HERE/"catalog.tmp"
    tmp.write_text(json.dumps(catalog, ensure_ascii=False, indent=1)+"\n", encoding="utf-8")
    tmp.replace(HERE/"catalog.json")
    print(len(tracks), "tracks", len(scenes), "takes", len(parts), "scenes")
    print("No loop marker:", [(r["id"],r["end"]-r["start"]) for r in tracks if not r["loop"]])


if __name__ == "__main__":
    main()
