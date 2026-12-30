"""Place the existing timed board and rehearsal next to their corresponding shots.

The v7 board is one timed audio file with 117 stills. Its 25 S1 entries
contain 47 shot marks and two detail changes. Use those marks, never row numbers.
"""

from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache

from .segments import E, P, Path, av, cv2, d, ff, np, read, save, saveim, sha, sp

root = E / "_internal/scene_shots"
directory = P / "ep01_arc_v7"
board = read(directory / "audio_preview.json")
exercise = P / "ep01_hall080"
rehearsal = read(exercise / "preview.json")
H = lru_cache(None)(sha)


def collect():
    assert H(rehearsal["video"]) == rehearsal["sha256"]
    rows = []
    for t in board["items"]:
        for j, f in enumerate(t["frames"]):
            name = Path(f["image"]).stem
            n = round(f["t"] * 24)
            assert f["referenceUse"] == "review-only"
            if name.endswith("_detail"):
                rows[-1]["frames"].append((n, f["image"]))
                continue
            if name.startswith("st"):
                name = t["chapter"] + "_" + name
            assert name == d["items"][len(rows)]["shot"], (name, len(rows))
            rows.append(
                dict(
                    shot=name,
                    start=n,
                    frames=[(n, f["image"])],
                    source=directory.as_posix(),
                    audio=board["audio"],
                    label="有声分镜 · v7",
                )
            )
    assert len(rows) == len(d["items"])
    for j, row in enumerate(rows):
        row["end"] = rows[j + 1]["start"] if j + 1 < len(rows) else round(board["duration"] * 24)
        assert row["start"] < row["end"]
        if j < 47:
            assert row["start"] == round(d["items"][j]["t"] * 24)
        yield row
    for t in rehearsal["items"]:
        yield dict(
            shot=t["chapter"] + "_" + t["shot"],
            source=exercise.as_posix(),
            label="走位预演 · 080",
            start=round(t["t"] * 24),
            end=round(t["end"] * 24),
            video=rehearsal["video"],
        )


def verify(out, n):
    if not out.is_file():
        return False
    with av.open(str(out)) as c:
        v, a = c.streams.video[0], c.streams.audio[0]
        return (
            v.start_time == a.start_time == 0
            and v.frames == n
            and abs(float(a.duration * a.time_base) - n / 24) < 0.001
        )


def cut(row):
    start, end = row["start"], row["end"]
    outdir = root / ("blocking080" if row.get("video") else "boards_v7")
    outdir.mkdir(parents=True, exist_ok=True)
    output = outdir / (row["shot"] + ".mp4")
    tmp = outdir / (row["shot"] + ".tmp.mp4")
    thumb = outdir / (row["shot"] + ".jpg")
    frames = row.get("frames")
    if not verify(output, end - start):
        length = f"{(end - start) / 24:.9f}"
        args = [
            "-af",
            f"aresample=48000,apad,atrim=end_sample={(end - start) * 2000},asetpts=PTS-STARTPTS",
            "-c:v",
            "libx264",
            "-threads",
            "3",
            "-preset",
            "veryfast",
            "-crf",
            "16",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            str(tmp),
        ]
        if frames:
            base = [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-f",
                "rawvideo",
                "-s",
                "1280x720",
                "-pix_fmt",
                "bgr24",
                "-framerate",
                "24",
                "-i",
                "pipe:0",
                "-ss",
                f"{start / 24:.9f}",
                "-i",
                board["audio"],
                "-map",
                "0:v:0",
                "-map",
                "1:a:0",
            ]
            with sp.Popen(base + args, stdin=sp.PIPE) as proc:
                for i, (pos, path) in enumerate(frames):
                    im = cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)
                    assert im.shape == (720, 1280, 3), path
                    count = (frames[i + 1][0] if i + 1 < len(frames) else end) - pos
                    buf = im.tobytes()
                    for _ in range(count):
                        proc.stdin.write(buf)
                proc.stdin.close()
                assert proc.wait() == 0
        else:
            ff(
                "-ss",
                f"{start / 24:.9f}",
                "-i",
                row["video"],
                "-map",
                "0:v:0",
                "-map",
                "0:a:0",
                "-t",
                length,
                *args,
            )
        assert verify(tmp, end - start), (row["shot"], end - start)
        tmp.replace(output)
    if not thumb.is_file():
        with av.open(str(output)) as c:
            img = next(c.decode(video=0)).to_ndarray(format="bgr24")
            saveim(thumb, cv2.resize(img, (480, 270), interpolation=cv2.INTER_AREA))
    row["clip"] = output.as_posix()
    row["poster"] = thumb.as_posix()
    row["sha"] = H(output)
    return row


def main():
    rows = list(collect())
    with ThreadPoolExecutor(3) as pool:
        info = list(pool.map(cut, rows))
    meta = dict(
        board=H(directory / "audio_preview.json"),
        audio=H(board["audio"]),
        blocking=H(rehearsal["video"]),
        items=info,
    )
    save(root / "boards.json", meta)
    print(len(info), "video excerpts", len(set(row["shot"] for row in info)), "shot IDs")


if __name__ == "__main__":
    main()
