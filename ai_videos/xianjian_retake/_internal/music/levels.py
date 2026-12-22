"""Measure review gain only. Never change source audio or editing levels."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import re
import subprocess

from collect import HERE, read, sha


def level(path: Path):
    result = subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",str(path),"-af","ebur128",
                             "-f","null","-"],capture_output=True,check=True)
    loudness = re.findall(rb"I:\s+(-?\d+\.\d+) LUFS",result.stderr)
    return sha(path), float(loudness[-1])


if __name__ == "__main__":
    values = {}
    with ThreadPoolExecutor(4) as pool:
        for track in read(HERE/"catalog.json")["tracks"]:
            key = f"{track['id']:03}"
            files = [HERE/"original"/f"{key}.wav"]+[HERE/"arrangements"/key/v/"music.wav" for v in "AB"]
            trio = dict(pool.map(level,files))
            assert len(trio) == 3
            for digest, value in trio.items():
                values[digest] = round(10**((min(trio.values())-value)/20),4)
    (HERE/"levels.json").write_text(json.dumps(values,indent=1)+"\n",encoding="utf8")
    print(len(values),min(values.values()),max(values.values()))
