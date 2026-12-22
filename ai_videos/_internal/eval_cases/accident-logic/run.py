"""First-draft consistency test. The only measured values come from the prompt itself."""
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re
import unicodedata
from PIL import Image

BASE = Path(__file__).resolve().parent
# A reviewer locates facts in a single passage, without entering a score or a number.
FIELDS = {"fixed_path", "conditions", "first_sight", "immediate_braking", "collision",
          "stopping_distance", "remaining_distance"}


def read(p):
    return json.loads(p.read_text(encoding="utf-8"))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def metres(phrase):
    found = re.fullmatch(r"([0-9]+(?:\.[0-9]+)?)\s*(米|厘米|公分|m|cm)",
                         unicodedata.normalize("NFKC", phrase))
    if found is None:
        raise ValueError("Expected one distance")
    n = Decimal(found[1])
    if n <= 0:
        raise ValueError("Non-positive distance")
    return n if found[2] in ("米", "m") else n / 100


def inspect_text(prompt, observation):
    """Positive stopping margin contradicts a collision under these explicit conditions."""
    if observation is None:
        return None
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("Missing prompt")
    if set(observation) != {"sha256", "spans"} or digest(prompt.encode()) != observation["sha256"]:
        raise ValueError("Unreviewed text or extra judgement")
    spans = observation["spans"]
    if set(spans) != FIELDS:
        raise ValueError("Incomplete evidence")
    facts = {}
    for key, pair in spans.items():
        if (not isinstance(pair, list) or len(pair) != 2 or any(type(i) is not int for i in pair)
                or not 0 <= pair[0] < pair[1] <= len(prompt)):
            raise ValueError("Bad text location")
        facts[key] = prompt[pair[0]:pair[1]]
        if not facts[key].strip():
            raise ValueError("Blank evidence")
    for key, parent in (("remaining_distance", "first_sight"), ("stopping_distance", "conditions")):
        a, b = spans[key]
        x, y = spans[parent]
        if not x <= a < b <= y or (a and prompt[a-1] in "0123456789.-+"):
            raise ValueError("Distance not grounded in the relevant sentence")
    anchored = sorted(spans[k] for k in FIELDS if not k.endswith("_distance"))
    if any(a[1] > b[0] for a, b in zip(anchored, anchored[1:])):
        raise ValueError("Overlapping evidence")
    stop = metres(facts["stopping_distance"])
    gap = metres(facts["remaining_distance"])
    # Exact contact at zero speed is not evidence of a forceful impact.
    verdict = None if gap == stop else gap < stop
    return dict(facts=facts, clearance_m=str(gap), stop_m=str(stop),
                margin_m=str(gap-stop), collision_explained=verdict)


def main():
    for rel, expected in read(BASE / "manifest.json").items():
        path = BASE / rel
        if (path.is_symlink() or not path.resolve().is_relative_to(BASE)
                or digest(path.read_bytes()) != expected):
            raise SystemExit("Corrupt sample: " + rel)
    output = {}
    for side in ("before", "after"):
        f = BASE / side
        with Image.open(f / "prompt.png") as picture:
            picture.verify()  # Reader aid only.
        facts = inspect_text(read(f / "input.json")["text"], read(f / "evidence.json"))
        if facts is None or facts["collision_explained"] is None:
            raise SystemExit("Cannot score this prompt")
        output[side] = facts["collision_explained"]
    print(json.dumps(output, sort_keys=True))
    if output != {"before": False, "after": True}:
        raise SystemExit("Regression")


if __name__ == "__main__":
    main()
