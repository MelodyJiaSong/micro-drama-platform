"""Check an explicitly locked action between two cues in actual prompt text."""
import hashlib
import json
from pathlib import Path
import re
import unicodedata

from PIL import Image

BASE = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def clean(sentence):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", sentence).strip())


def performance(text):
    """Only standalone action sentences count. Exclude dialogue, headings and notes."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Empty prompt")
    actions = []
    for line in text.splitlines():
        m = re.fullmatch(r"\s*表演[：:](.+)", line)
        if m:
            actions.extend(clean(s) for s in re.split(r"[。！？!?]", m[1]) if clean(s))
    return actions


def diagnose(text, lock):
    """None means no applicable obligation. Never guess a contract from the scene."""
    if lock is None:
        return None
    roles = ("start", "bridge", "end")
    if not isinstance(lock, dict) or set(lock) != set(roles):
        raise ValueError("Invalid anchor contract")
    labels = {}
    for name in roles:
        if not isinstance(lock[name], list) or not lock[name]:
            raise ValueError("Empty alternatives")
        for option in lock[name]:
            if not isinstance(option, str) or not clean(option) or re.search(r"[。！？!?\r\n]", option):
                raise ValueError("A cue must be a complete sentence without a terminator")
            s = clean(option)
            if s in labels:
                raise ValueError("Ambiguous cue")
            labels[s] = name
    found = [labels[s] for s in performance(text) if s in labels]
    if found.count("start") != 1 or found.count("end") != 1:
        return "anchors"
    if found.index("start") >= found.index("end"):
        return "order"
    if "bridge" not in found:
        return "omitted"
    return "retained" if found == list(roles) else "misplaced-or-repeated"


def main():
    for rel, expected in read(BASE / "manifest.json").items():
        path = BASE / rel
        if (path.is_symlink() or not path.resolve().is_relative_to(BASE)
                or hashlib.sha256(path.read_bytes()).hexdigest() != expected):
            raise SystemExit("Invalid fixture: " + rel)
    lock = read(BASE / "lock.json")
    output = {}
    for side in ("before", "after"):
        with Image.open(BASE / side / "prompt.png") as im:
            im.verify()  # Context only. Pixels never decide the prompt grade.
        sample = read(BASE / side / "input.json")
        reason = diagnose(sample["text"], lock)
        if reason not in ("omitted", "retained"):
            raise SystemExit("Uncontrolled or out-of-scope input")
        output[side] = reason == "retained"
    print(json.dumps(output, sort_keys=True))
    if output != {"before": False, "after": True}:
        raise SystemExit("Regression")


if __name__ == "__main__":
    main()
