"""Check bindings, rendered files, note events and the selected scene map."""

import json
import sys
import wave
from collections import Counter
from urllib.request import urlopen

from arrange import HERE, LEAD, arrange, read_notes
from collect import GAME, ROOT, read, sha
from seating import validate_parts


def main():
    with urlopen(
        "http://127.0.0.1:8766/api/game-capture/music?drama=ai_videos/xianjian_retake",
        timeout=45,
    ) as r:
        data = json.load(r)
    assert data["current"]
    sources, requests, renders = set(), set(), set()
    total = 0
    index = read(GAME / "index.json")["scenes"]
    assert {s["id"] for s in index} == {s["game"] for s in data["scenes"]}
    mapped = [(r["episode"], r["scene"]) for r in data["scenes"] if r.get("episode")]
    assert len(mapped) == len(set(mapped))
    for scene in data["scenes"]:
        for c in scene["cues"]:
            assert c["end"] > c["start"] >= 0
            if c["track"]:
                assert any(t["id"] == c["track"] for t in data["tracks"])
    for t in data["tracks"]:
        k = t["id"]
        version = t["versions"]
        assert set(version) == {"original", "A", "B"}, k
        assert sha(ROOT / t["file"]) == t["sha256"]
        sources.add(t["sha256"])
        ticks, events, log = read_notes(k)
        if t["loop"]:
            assert abs(ticks / 70 - (t["end"] - t["start"]) / 1000) < 0.55, k
        main_line = Counter(
            (a, b, p)
            for a, b, c, p, v, drum in events
            if c == LEAD.get(k, 0) and v and not drum
        )
        assert main_line, k
        total += sum(main_line.values())
        for v in "AB":
            path = ROOT / version[v]["file"]
            if "--stage" in sys.argv and v == "B":
                path = HERE / "concert" / f"{k:03}" / v / "music.wav"
            rec = read(path.parent / "receipt.json")
            assert (
                rec["edition"] == ("concert-3" if v == "B" else "concert-2")
                and rec["track"] == k
                and rec["version"] == v
            )
            if "--stage" in sys.argv and v == "B":
                assert rec["sha256"] != version[v]["sha256"]
            else:
                assert rec["sha256"] == version[v]["sha256"]
            assert rec["original"] == t["sha256"] and rec["performance"] == log
            score = read(path.parent / "score.json")
            assert score == arrange(k, v, t["sha256"])
            assert not main_line - Counter(
                (a, b, p) for _, a, b, p, _, _ in score["notes"]
            )
            if v == "B":
                validate_parts(score)
            if v == "A":
                # Additional desks may only double an original note in unison or one octave below.
                source = Counter((a, b, p) for a, b, c, p, vol, drum in events if vol)
                played = Counter((a, b, p) for _, a, b, p, _, _ in score["notes"])
                assert not source - played, (k, source - played)
                assert all(
                    (a, b, p + 12) in source
                    for a, b, p in played.keys() - source.keys()
                ), k
            assert rec["score"] == sha(path.parent / "score.json")
            assert rec["sha256"] == sha(path)
            with wave.open(str(path), "rb") as h:
                assert (h.getsampwidth(), h.getframerate(), h.getnchannels()) == (
                    3,
                    44100,
                    2,
                )
                assert h.getnframes() == ticks * 630 + 88200
                assert len(h.readframes(h.getnframes())) == h.getnframes() * 6
            requests.add(rec["request_id"])
            renders.add(rec["sha256"])
    assert len(sources) == len(data["tracks"]) and len(requests) == len(
        renders
    ) == 2 * len(sources)
    print(
        len(sources),
        "sources",
        len(renders),
        "renders",
        total,
        "melody events per edition",
        len(mapped),
        "scenes",
        len(index),
        "game scenes",
    )
    print(
        "Unmapped game tracks:",
        sources
        - {
            t["sha256"]
            for t in data["tracks"]
            if any(c["track"] == t["id"] for s in data["scenes"] for c in s["cues"])
        },
    )
    print("Cuts:", Counter(r["episode"] for r in data["scenes"] if "episode" in r))


if __name__ == "__main__":
    main()
