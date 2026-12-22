"""Two performance scores from the game's 70 Hz playback event log."""

import hashlib
import json
from collections import defaultdict
from pathlib import Path

from inn import inn

HERE = Path(__file__).resolve().parent
DRUMS = ["bass", "snare", "tom", "cym", "tamb"]
PERCUSSION = {
    (31, 5): "snare",
    (49, 6): "bass",
    (49, 7): "tom",
    (49, 8): "tamb",
    (36, 0): "tamb",
    (10, 8): "triangle",
    (71, 7): "tamb",
    (77, 7): "triangle",
    (70, 8): "tamb",
}
LEAD = {1: 0, 36: 3, 37: 2, 42: 1, 60: 1, 70: 1, 74: 3, 75: 2, 76: 1}
BATTLE = {2, 3, 11, 37, 38, 39, 40, 42, 45, 74, 86}
TOWN = {14, 31, 49, 50, 51, 71}


def read_notes(k):
    raw = (HERE / "performance" / f"{k:03}.txt").read_bytes()
    events = [list(map(int, s.split())) for s in raw.splitlines()]
    active, notes = {}, []
    mult, volume, bend = [1] * 16, [115] * 16, [128] * 16

    def finish(c, t):
        if c in active:
            start, pitch, vol, drum = active.pop(c)
            if t > start:
                notes.append((start, t, c, pitch, vol, drum))

    for tick, kind, c, value, flag in events:
        if kind == 13:
            mult[c] = value
        if kind == 11:
            volume[c] = min(value, 127)
        if kind == 10:
            bend[c] = value
        if kind != 12:
            continue
        finish(c, tick)
        if value:
            drum = DRUMS[c - 6] if flag and c >= 6 else PERCUSSION.get((k, c))
            shift = {0: -12, 1: 0, 2: 12, 3: 19, 4: 12, 6: 0, 14: 12}.get(mult[c], 0)
            if (k, c) == (31, 6) and mult[c] == 3:
                drum = "tamb"
            if k in (51, 74) and c == 4:
                drum = "bass" if value == 47 else "tamb"
            pitch = value + shift
            if abs(bend[c] - 128) > 48:
                pitch += round((bend[c] - 128) / 128, 2)
            if drum:
                pitch = 60
            elif pitch > 100:
                pitch -= 12
            active[c] = (tick, pitch, volume[c], drum)
    for c in list(active):
        finish(c, tick)
    return tick, sorted(notes), hashlib.sha256(raw).hexdigest()


PANS = dict(
    zip(
        [
            "vn",
            "vs",
            "vp",
            "va",
            "as",
            "ap",
            "cp",
            "ce",
            "cs",
            "cb",
            "bs",
            "hp",
            "gl",
            "fl",
            "fs",
            "cl",
            "cls",
            "os",
            "ob",
            "bn",
            "hn",
            "ho",
            "tr",
            "tim",
            "sn",
            "tri",
            "cy",
            "tamb",
            "tom",
            "bass",
        ],
        [
            -0.42,
            -0.42,
            -0.4,
            0.12,
            0.1,
            0.12,
            0.36,
            0.36,
            0.36,
            0.28,
            0.27,
            -0.55,
            0.35,
            -0.12,
            -0.13,
            0.16,
            0.16,
            0.06,
            0.06,
            0.23,
            -0.25,
            -0.25,
            0.30,
            -0.15,
            -0.31,
            0.43,
            0.24,
            0.25,
            0.2,
            -0.07,
        ],
    )
)


def arrange(k, version, original):
    ticks, notes, source = read_notes(k)
    lead = LEAD.get(k, 0)
    melody = [
        [a, b, p] for a, b, c, p, v, drum in notes if v and c == lead and not drum
    ]
    score = []

    def add(name, a, b, p, gain, pan=None):
        score.append(
            [name, a, b, p, round(float(gain), 5), PANS[name] if pan is None else pan]
        )

    details = {}
    if version == "B":
        from seating import seat
        from variations import variation

        variation(
            k, add, notes, ticks, lead, PEDAL.get(k), REPLY.get(k), ECHO.get(k, [])
        )
        score, details = seat(k, score, melody)
    elif k == 31:
        inn(add, notes, ticks, False)
    else:
        ensemble(k, add, notes, ticks, version == "B")
    assert score
    return {
        "track": k,
        "version": version,
        "original": original,
        "performance": source,
        "ticks": ticks,
        "melody": hashlib.sha256(json.dumps(melody).encode()).hexdigest(),
        "edition": "concert-3" if version == "B" else "concert-2",
        **details,
        "lead_notes": len(melody),
        "notes": score,
    }


# Each phrase group has a principal and a supporting family, with register changes at the break.
# Four letters / eight letters cover four / eight phrases. Contrasts follow repeats.
FAMILIES = {
    1: ("shsh", "wwss"),
    2: ("tttt", "wwst"),
    3: ("ttts", "wstt"),
    8: ("fofo", "owss"),
    10: ("ooso", "sfow"),
    11: ("ttst", "fsst"),
    12: ("osof", "ssfo"),
    14: ("wfof", "swws"),
    24: ("osso", "foss"),
    30: ("hhhh", "sshh"),
    33: ("soos", "wffs"),
    34: ("ffsf", "wsos"),
    36: ("hhsh", "wssh"),
    37: ("ttst", "ssht"),
    38: ("stts", "ttst"),
    39: ("tshs", "sstt"),
    40: ("ttst", "sstt"),
    42: ("ftst", "sttt"),
    45: ("fsft", "ssft"),
    47: ("wfss", "swfs"),
    49: ("owfo", "swwf"),
    50: ("fwow", "ssfo"),
    51: ("wofw", "sfso"),
    55: ("osos", "fows"),
    60: ("hhss", "wwsh"),
    61: ("ffff", "wwff"),
    65: ("woos", "ssow"),
    70: ("ooss", "ffos"),
    71: ("wfow", "ssfw"),
    74: ("oost", "ssft"),
    75: ("wwos", "sfof"),
    76: ("ofso", "ssff"),
    77: ("offo", "ssof"),
    78: ("wsso", "fows"),
    82: ("osso", "fsow"),
    86: ("sstt", "twst"),
    87: ("ooso", "sfos"),
}
# Main pedal, FM reverb channels and subsidiary melodic answer.
PEDAL = {
    1: 5,
    2: 8,
    3: 5,
    8: 5,
    10: 5,
    11: 8,
    12: 5,
    14: 5,
    24: 5,
    30: 3,
    33: 2,
    34: 3,
    36: 8,
    37: 5,
    38: 5,
    39: 5,
    40: 5,
    42: 5,
    45: 5,
    47: 5,
    49: 5,
    50: 5,
    51: 5,
    55: 5,
    60: 8,
    65: 5,
    70: 5,
    71: 4,
    74: 5,
    75: 5,
    76: 5,
    77: 5,
    78: 5,
    82: 5,
    86: 5,
    87: 3,
}
ECHO = {
    1: [8],
    2: [6],
    8: [1, 2],
    10: [2],
    12: [2],
    14: [1],
    24: [1, 6],
    30: [1, 2, 6, 7],
    33: [3, 7, 8],
    34: [1, 5],
    37: [3],
    39: [1],
    47: [1],
    49: [1],
    50: [1, 3],
    51: [2, 8],
    55: [1, 8],
    60: [3, 5],
    65: [1],
    70: [2, 6],
    71: [1],
    74: [2, 8],
    75: [1, 4, 7],
    76: [4, 6],
    77: [1, 2],
    78: [6],
    86: [1],
    87: [1, 5, 7],
}
REPLY = {
    1: 3,
    8: 3,
    10: 1,
    12: 4,
    14: 2,
    24: 2,
    33: 6,
    36: 5,
    37: 0,
    38: 2,
    39: 4,
    40: 2,
    42: 2,
    47: 2,
    49: 2,
    50: 2,
    51: 3,
    55: 6,
    60: 6,
    65: 2,
    70: 4,
    71: 8,
    74: 1,
    75: 3,
    76: 3,
    77: 8,
    78: 2,
    82: 1,
    86: 4,
    87: 4,
}


def strings(p, d):
    if d < 20:
        return "vn" if p >= 64 else "va" if p >= 54 else "ce" if p >= 35 else "cb"
    return "vs" if p >= 62 else "as" if p >= 54 else "cs" if p >= 36 else "bs"


def pluck(p):
    return (
        "hp"
        if p > 82
        else "vp"
        if p >= 65
        else "ap"
        if p >= 53
        else "cp"
        if p >= 42
        else "cb"
    )


def wind(f, p, d):
    if f == "s":
        return strings(p, d)
    if f == "t" and 56 <= p <= 81 and d < 26:
        return "tr"
    if f in "ht" and 45 <= p <= 66:
        return "hn" if d >= 20 else "ho"
    if p >= 82 or f == "f" and p >= 65:
        return "fs" if d >= 21 else "fl"
    if p >= 64 and f != "w":
        return "os" if d >= 21 else "ob"
    if p >= 54:
        return "cls" if d >= 21 else "cl"
    if p >= 36 and d < 23:
        return "bn"
    return strings(p, d)


def ensemble(k, add, notes, ticks, free):
    import math

    lead = LEAD.get(k, 0)
    dance = k in TOWN or k in {8, 34, 47}
    war = k in BATTLE
    families = FAMILIES[k][free]
    counts = defaultdict(int)
    last = defaultdict(lambda: -1000)
    for a, b, c, p, vel, drum in notes:
        if not vel:
            continue
        pos = a / ticks
        phrase = min(3, int(4 * pos))
        d = b - a
        if a - last[c] > 40:
            counts[c] = 0
        j = counts[c]
        counts[c] += 1
        last[c] = b
        pulse = (1, 0.76, 0.88, 0.77, 0.95, 0.8, 0.89, 0.81)[j % 8]
        arc = (0.83, 0.93, 0.88, 1.02)[phrase] + 0.11 * math.sin(
            math.pi * (pos * 8 % 1)
        )
        intensity = (
            arc * (0.74 + 0.26 * pulse if d >= 24 else pulse) * (vel / 115) ** 0.82
        )
        if drum:
            name = {"snare": "sn", "cym": "cy", "triangle": "tri"}.get(drum, drum)
            if free and (name in ("tamb", "tri") and j % 4 or not war and j % 2):
                continue
            gain = {
                "bass": 0.28,
                "tom": 0.15,
                "sn": 0.146,
                "cy": 0.15,
                "tamb": 0.044,
                "tri": 0.028,
            }[name]
            if k == 14 and name == "cy":
                gain = 0.023
            if not war:
                gain *= 0.62
            add(name, a, b, p, gain * intensity)
            continue
        if k == 61:
            # Rising magic figure. Share the dense upper run between two hands.
            touch = intensity * (1 - 0.42 * pos**3)
            add("hp" if p <= 78 else "fl", a, b, p, (0.64 if p <= 78 else 0.31) * touch)
            add("vp" if p <= 79 else "vn", a, b, p, 0.36 * touch)
            add("ap" if p < 78 else "vp", a, b, p - 12, 0.54 * touch)
            if free:
                add("hp", a, b, p - 12, 0.46 * touch)
                if c in (0, 3):
                    add("vs", a, min(ticks, a + 41), p, 0.21 * touch)
            continue
        if c == lead:
            f = families[phrase]
            # Winds project over a lower string line. Let the principal lead again after the break.
            bottom = p - 12 if p >= 77 or (war and p >= 69) else p
            primary = wind(f, p, d)
            if p >= 83:
                primary = wind("f", p, d)
            ratio = 0.37 if p >= 88 else 0.59 if p >= 80 else 0.83
            if k == 45 and p >= 87:
                ratio *= 0.55
            if primary == "tr":
                ratio = 0.65
            add(primary, a, b, p, ratio * intensity)
            support = (
                wind(
                    "t" if war and (not free or phrase >= 2) else "o" if dance else "w",
                    bottom,
                    d,
                )
                if f == "s" or p >= 83
                else strings(bottom, d)
            )
            if support == primary and p == bottom:
                support = pluck(p)
            add(support, a, b, bottom, (0.78 if bottom != p else 0.51) * intensity)
            if war and primary != "tr" and support != "tr" and 57 <= bottom <= 80:
                add("tr", a, b, bottom, (0.42 if d < 23 else 0.22) * intensity)
            if free:
                if (j % 2 == 0 or d >= 26) and p >= 58:
                    add(
                        "hp"
                        if not war
                        else "ho"
                        if bottom <= 66
                        else "va"
                        if bottom <= 82
                        else "vn",
                        a,
                        b,
                        bottom if war else p - 12,
                        0.4 * intensity,
                    )
                if dance and j % 4 == 0 and 62 <= p <= 84:
                    add("gl", a, b, p + 12, 0.16 * intensity)
                if not dance and not war and d >= 35 and p < 80:
                    add("hn" if k == 30 else "fs", a, b, p + 12, 0.17 * intensity)
            continue
        if c == PEDAL.get(k):
            if p >= 45 and (war or dance) and d < 40:
                add("ce" if war else "cp", a, b, p, 0.65 * intensity)
                add("cb", a, b, p - 12, 0.83 * intensity)
            else:
                add(
                    strings(p, d) if d > 28 or war else pluck(p),
                    a,
                    b,
                    p,
                    0.56 * intensity,
                )
                if d >= 29 or p < 42:
                    add("cb" if p <= 45 else "cp", a, b, p, 0.47 * intensity)
            if free:
                if war and j % 4 == 0:
                    add("tim", a, b, p if p < 51 else p - 12, 0.39 * intensity)
                elif dance and p >= 36:
                    add("bn", a, b, p, 0.47 * intensity)
                elif d >= 36:
                    # Rippling octave support for sustained bass notes.
                    for m in range(3):
                        x = a + round(d * m / 4)
                        add(
                            "hp",
                            x,
                            min(b, x + 28),
                            p + 12 + (12 if m == 2 else 0),
                            (0.44 - 0.066 * m) * intensity,
                        )
            continue
        if c in ECHO.get(k, []):
            if free:
                continue
            add(
                "hp" if p <= 78 else pluck(p) if p <= 82 else "fl",
                a,
                b,
                p,
                0.108 * intensity,
            )
            continue
        if c == REPLY.get(k):
            voice = wind("s" if not free else "w", p, d)
            add(voice, a, b, p, (0.39 if p < 82 else 0.21) * intensity)
            if free and p >= 70:
                add(pluck(p - 12), a, b, p - 12, 0.49 * intensity)
            continue
        if p >= 86:
            add(
                "gl" if p >= 90 else "fl",
                a,
                b,
                p,
                (0.061 if j % 2 else 0.1) * intensity,
            )
            if free and j % 2 == 0:
                add("hp", a, b, p - 24, 0.35 * intensity)
            continue
        if d >= 25:
            voice = (
                wind("h", p, d) if (c + free) % 3 == 0 and p <= 66 else strings(p, d)
            )
        elif war:
            voice = wind("h", p, d) if c % 2 == 0 and p < 64 else strings(p, d)
        elif dance:
            voice = pluck(p) if (c + free) % 2 else wind("w", p, d)
        else:
            voice = "hp" if c % 2 else pluck(p)
        gain = 0.3 if d < 25 else 0.254
        if free and j % 2 and d < 22 and not war:
            gain *= 0.44
        add(voice, a, b, p, gain * intensity)
