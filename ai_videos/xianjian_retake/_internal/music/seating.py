"""Concert-pitch part writing and playability checks for B."""

from collections import Counter, defaultdict
from itertools import combinations, pairwise

# These are working registers for this score, more conservative than solo limits.
REG = {
    "vn": (57, 90),
    "vs": (55, 93),
    "vp": (57, 82),
    "va": (49, 77),
    "as": (49, 76),
    "ap": (49, 72),
    "ce": (36, 66),
    "cs": (36, 66),
    "cp": (36, 64),
    "cb": (28, 52),
    "bs": (28, 52),
    "hp": (35, 85),
    "gl": (79, 103),
    "fl": (62, 96),
    "fs": (62, 94),
    "cl": (53, 83),
    "cls": (53, 82),
    "ob": (60, 83),
    "os": (60, 82),
    "bn": (35, 62),
    "tr": (55, 79),
    "ho": (44, 68),
    "hn": (44, 67),
    "tim": (38, 53),
}
SECTION = {
    name: g
    for g, names in {
        "violin": "vn vs",
        "viola": "va as",
        "cello": "ce cs",
        "flute": "fl fs",
        "oboe": "ob os",
        "clarinet": "cl cls",
        "horn": "ho hn",
        "bassoon": "bn",
        "trumpet": "tr",
        "harp": "hp",
        "bells": "gl",
        "timpani": "tim",
        "bass": "bs",
        "bass-pizz": "cb",
        "violin-pizz": "vp",
        "viola-pizz": "ap",
        "cello-pizz": "cp",
    }.items()
    for name in names.split()
}
WINDS = {"flute", "oboe", "clarinet", "bassoon", "trumpet", "horn"}
SHORT = {
    "fl": "fs",
    "cl": "cls",
    "ob": "os",
    "ho": "hn",
    "vn": "vs",
    "va": "as",
    "ce": "cs",
}
PIZZ = {"ap", "cp", "vp", "cb"}
# Each harp uses one fixed diatonic tuning. Chromatic tones pass to string desks.
SCALES = [
    tuple(sorted((root + x) % 12 for x in (0, 2, 4, 5, 7, 9, 11))) for root in range(12)
]
DRUM_RANGES = [(38, 45), (41, 48), (44, 51), (48, 53)]


def octave(p, lo, hi):
    return min(
        (p + n for n in range(-84, 85, 12) if lo <= p + n <= hi),
        key=lambda x: abs(x - p),
    )


def phrase_register(line, lo, hi):
    """Minimise octave breaks, moving them to rests instead of mid-motif."""
    if not line:
        return []
    layers = []
    prev = {None: 0}
    for i, (a, b, p) in enumerate(line):
        layer = {}
        for y in [p + n for n in range(-84, 85, 12) if lo <= p + n <= hi]:

            def move(x, y=y, prev=prev, i=i, a=a, p=p):
                if x is None:
                    return 0
                _, end, q = line[i - 1]
                interval = y - x
                return prev[x] + (0.15 if a - end >= 13 else 1) * (
                    abs(interval - (p - q)) * 1.4 + max(abs(interval) - 7, 0) * 2
                )

            x = min(prev, key=move)
            layer[y] = (move(x) + abs(y - (lo + hi) / 2) * 0.13, x)
        layers.append(layer)
        prev = {y: v[0] for y, v in layer.items()}
    y = min(prev, key=prev.get)
    path = []
    for layer in reversed(layers):
        path.append(y)
        y = layer[y][1]
    return path[::-1]


def voicing(notes, lead, pedal, echo, t, span, root):
    # Fit observed pitches to triads, open fifths, suspensions and inversions.
    # Do not force a major/minor third where only a fifth is established.
    weights = Counter()
    for x, y, c, p, v, dr in notes:
        if dr or not v or c in echo or c == pedal:
            continue
        overlap = min(y, t + span) - max(x, t)
        if overlap <= 0:
            continue
        accent = 1.3 if x <= t + 1 else 1.0
        if c == lead and overlap < span * 0.23:
            accent *= 0.28
        weights[round(p - root) % 12] += overlap * accent
    choices = [
        (0,),
        (0, 7),
        (0, 5),
        (0, 3),
        (0, 4),
        (0, 8),
        (0, 9),
        (0, 3, 7),
        (0, 4, 7),
        (0, 5, 7),
        (0, 2, 7),
        (0, 3, 8),
        (0, 4, 9),
        (0, 5, 8),
        (0, 5, 9),
        (0, 3, 6),
        (0, 4, 10),
        (0, 7, 10),
        (0, 7, 9),
    ]

    def weight(chord):
        return sum(weights[n] - 0.12 * span for n in chord[1:])

    return [root + n for n in max(choices, key=weight)]


def tuning(score):
    # Pick up to four fixed pitches that will fit four different bowls.
    counts = Counter(round(p) % 12 for name, a, b, p, g, pan in score if name == "tim")
    if not counts:
        return {}
    best = (-1, {})
    for size in range(1, min(4, len(counts)) + 1):
        for pcs in combinations(sorted(counts), size):
            for slots in combinations(DRUM_RANGES, size):
                from itertools import permutations

                for order in permutations(pcs):
                    pits = [
                        next((p for p in range(l, h + 1) if p % 12 == n), None)
                        for n, (l, h) in zip(order, slots)
                    ]
                    if None in pits or any(v - u < 2 for u, v in pairwise(pits)):
                        continue
                    val = sum(counts[x] for x in pcs) - 0.01 * sum(
                        abs(p - (l + h) / 2) for p, (l, h) in zip(pits, slots)
                    )
                    if val > best[0]:
                        best = (val, dict(zip(order, pits)))
    return best[1]


def strings(p, d, plucked=False):
    if plucked and p <= 82:
        return "vp" if p >= 65 else "ap" if p >= 53 else "cp" if p >= 40 else "cb"
    if p < 36:
        return "bs"
    if p < 52:
        return "cs" if d >= 18 else "ce"
    if p < 62:
        return "as" if d >= 18 else "va"
    if p > 93:
        return "fl"
    return "vs" if d >= 19 or p > 90 else "vn"


def playable(name, p):
    return name not in REG or REG[name][0] <= p <= REG[name][1]


def seat(k, score, line):
    drums = tuning(score)
    scale = max(
        SCALES,
        key=lambda pcs: sum(
            g
            for name, a, b, p, g, pan in score
            if name == "hp" and round(p) % 12 in pcs
        ),
    )
    plan = []
    main = {tuple(r) for r in line}
    for name, a, b, p, g, pan in score:
        d = b - a
        theme = (a, b, p) in main
        if name == "tim":
            if round(p) % 12 not in drums:
                # Use an unpitched stroke instead of a last-second pedal change.
                name, p, g = "tom", 60, g * 0.48
            else:
                p = drums[round(p) % 12]
        if name == "gl" and p < 79:
            if theme:
                name = strings(p, d, True)
            else:
                p, g = p + 12, g * 0.67
        if name == "hp" and (round(p) % 12 not in scale or p != round(p)):
            name = strings(p, d, True)
            g *= 0.89
        if name in PIZZ and p > 80 and d <= 12:
            name = strings(p, d)
        if name == "bn" and d >= 24:
            name = "cs" if p < 55 else "cls"
        if name == "tr" and d >= 22:
            name = "hn" if p <= 67 else "vs"
        if name in SHORT and d >= 23:
            name = SHORT[name]
        if name in ("fs", "os", "cls", "hn") and d > 285:
            name = strings(p, d)
        if name in PIZZ | {"hp", "gl"} and theme and d > 54:
            plan.append([strings(p, d), a, b, p, round(g * 0.43, 5), -0.17])
        if p > 96 and name in REG:
            # Bell overtones colour the top notes. The line below carries the body.
            name = "gl"
            g = min(0.13, g)
        if not playable(name, p):
            name = strings(p, d, name in PIZZ)
        if not playable(name, p):
            name = strings(p, d)
        if name == "fl" and p >= 93:
            g = min(0.38, g)
        if name in ("vp", "ap") and d > 32 and not theme:
            g *= 0.82
        plan.append([name, a, b, p, round(g, 5), pan])
    # Keep seconds in passing figures. Clear unprepared sustained semitone
    # collisions against a held theme note in the newly composed backing.
    clean = []
    for row in plan:
        name, a, b, p, g, _ = row
        if (
            (a, b, p) not in main
            and name in REG
            and b - a >= 17
            and any(
                min(b, y) - max(a, x) >= 16 and abs(round(q - p)) in (1, 13)
                for x, y, q in main
            )
        ):
            continue
        clean.append(row)
    return assign(clean, drums, scale)


def assign(plan, drums, scale):
    # Allocate distinct musicians to short repeated figures, chords and breath relief.
    parts = defaultdict(list)
    result = []
    chairs = []
    seen = set()
    for name, a, b, p, g, pan in sorted(plan, key=lambda r: (r[1], -r[4])):
        key = (name, a, b, p)
        if key in seen:
            continue
        seen.add(key)
        family = SECTION.get(name, name)
        if family == "harp":
            # A single harp. Reassign collisions and stretches between close attacks.
            hand = "harp-L" if p < 60 else "harp-R"
            recent = [(t, q) for _, t, _, q in parts[hand] if a - t < 8]
            if any(
                abs(p - q) > 12 or (a - t < 5 and (p == q or a != t)) for t, q in recent
            ):
                name = strings(p, b - a, True)
                family = SECTION[name]
                g = round(g * 0.79, 5)
            else:
                family = hand
        slots = parts[family]
        wind = family in WINDS

        def free(state, wind=wind, a=a, b=b, p=p, family=family):
            start, last, end, pitch = state
            if a < end:
                return False
            if wind and (a - last < 8 or (a - end < 21 and b - start > 385)):
                return False
            if wind and a - last < 13 and abs(pitch - p) > 7:
                return False
            return not (family.endswith("pizz") and a - last < 12)

        available = [i for i, state in enumerate(slots) if free(state)]
        if available:
            i = min(available, key=lambda j, slots=slots, p=p: abs(slots[j][3] - p))
            origin = slots[i][0] if a - slots[i][2] < 21 else a
            slots[i] = (origin, a, b, p)
        else:
            if wind and len(slots) >= (4 if family == "horn" else 2):
                name = strings(p, b - a)
                if name == "fl":
                    name = "gl"
                family = SECTION[name]
                slots = parts[family]
                wind = False
                g = round(g * 0.86, 5)
                available = [
                    j
                    for j, state in enumerate(slots)
                    if free(state, wind=False, family=family)
                ]
            if available:
                i = available[0]
                slots[i] = (a, a, b, p)
            else:
                i = len(slots)
                slots.append((a, a, b, p))
        if wind:
            pan = round(pan + (0.042 if i % 2 else -0.042), 4)
        result.append([name, a, b, p, g, pan])
        chairs.append(f"{family}-{i + 1}")
    return result, {
        "parts": chairs,
        "timpani": sorted(drums.values()),
        "harp_scale": list(scale),
    }


def validate_parts(score):
    """Recompute the checks from final event/part rows, independent of assignment."""
    assert len(score["notes"]) == len(score["parts"])
    assert score["harp_scale"] in [list(k) for k in SCALES]
    drums = score["timpani"]
    assert len(drums) <= 4
    assert any(
        all(lo <= p <= hi for p, (lo, hi) in zip(drums, slots))
        for slots in combinations(DRUM_RANGES, len(drums))
    )
    last = {}
    for (name, a, b, p, g, pan), chair in zip(score["notes"], score["parts"]):
        family, num = chair.rsplit("-", 1)
        assert playable(name, p), (score["track"], chair, p)
        if name == "hp":
            assert p % 12 in score["harp_scale"]
        if name == "tim":
            assert p in drums
        onset, prev, end, pitch = last.get(chair, (a, -100, -100, 0))
        assert end <= a
        if a - end >= 21:
            onset = a
        if family in WINDS:
            assert int(num) <= (4 if family == "horn" else 2)
            assert b - onset <= 385 and a - prev >= 8
            assert a - prev >= 13 or abs(pitch - p) <= 7
        if family.endswith("pizz"):
            assert a - prev >= 12
        last[chair] = (onset, a, b, p)
