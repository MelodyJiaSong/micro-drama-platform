"""Alternate orchestral takes. Keep game melody timing, write a fresh accompaniment."""

from seating import phrase_register, voicing


def inn_dance(add, notes, ticks):
    # Four scenes: clockwork pizzicato, bassoon dance, brass parade, full ensemble.
    chords = [
        (37, 52, 56, 61),
        (40, 52, 56, 59),
        (35, 54, 59, 64),
        (35, 51, 54, 59),
        (37, 52, 56, 61),
        (40, 52, 56, 59),
        (35, 54, 59, 64),
        (37, 52, 56, 61),
        (40, 56, 59, 64),
        (37, 52, 56, 61),
        (35, 54, 59, 63),
        (35, 54, 59, 64),
        (33, 52, 57, 61),
        (37, 52, 56, 61),
        (35, 54, 59, 64),
        (35, 54, 59, 63),
    ]
    for a, b, c, p, v, dr in notes:
        if c != 0 or not v:
            continue
        bar, i = divmod(round(a * 256 / ticks), 16)
        w = [1, 0.7, 0.8, 0.74, 0.9, 0.74, 0.99, 0.82][i % 8]
        if bar < 4:
            add("vp" if p <= 82 and b - a >= 12 else "vn", a, b, p, 0.53 * w)
            add("ap" if p <= 81 else "vp", a, b, p - 12, 0.93 * w, 0.28)
            add("hp", a, b, p - 12, 0.67 * w)
            if i in (0, 4, 6, 10, 14):
                add("gl", a, b, p, 0.27 * w)
        elif bar < 8:
            add("vn", a, b, p, 0.44 * w)
            add("cl", a, b, p - 12, 0.89 * w)
            add("bn", a, b, p - 24, 0.77 * w)
        else:
            add("vn", a, b, p, 0.4 * w)
            # Let the brass punctuate rather than double every sixteenth.
            if i in (0, 3, 6, 8, 12, 14) and (bar not in (11, 15) or i < 8):
                add("tr", a, b, p - 12, (0.73 if bar < 12 else 0.86) * w)
            elif i % 2 == 0:
                add("cl", a, b, p - 12, 0.53 * w)
            add("va", a, b, p - 12, 0.65 * w)
            if bar >= 12 and not (bar == 15 and i >= 8):
                add("fl", a, b, p, 0.49 * w)
    for bar, (root, x, y, z) in enumerate(chords):

        def hit(inst, start, n, d, g, bar=bar):
            a = round((16 * bar + start) * ticks / 256)
            b = min(ticks, round((16 * bar + start + d) * ticks / 256))
            add(inst, a, b, n, g)

        if bar < 8:
            # Two bass gestures and displaced chord stabs leave space between phrases.
            for i, n in [(0, root), (6, root + 7), (12, root + 12)]:
                hit("cb" if i != 12 else "cp", i, n, 2.4, 0.79 if i == 0 else 0.61)
                if bar >= 2:
                    hit(
                        "bn" if bar < 4 else "ce",
                        i,
                        n + 12 if n <= 45 else n,
                        1.7,
                        0.42,
                    )
            for i in [3, 10] if bar < 4 else [3, 7, 10, 14]:
                hit("ap", i, y, 1.4, 0.52)
                hit("vp", i, z + 12, 1.3, 0.49)
                if bar >= 4:
                    hit("ho", i, x, 1.3, 0.42)
            if bar % 2:
                for j, n in enumerate(
                    [76, 75, 73, 68, 71, 73]
                    if bar in (1, 5)
                    else [71, 68, 66, 64, 66, 68]
                ):
                    i = [8, 9, 10, 12, 14, 15][j]
                    hit(
                        "ob" if bar < 4 else "fl",
                        i,
                        n + (12 if bar >= 4 else 0),
                        0.92,
                        0.67 if j % 2 == 0 else 0.49,
                    )
                    hit("hp", i, n - 12, 1, 0.45)
            if bar == 7:
                for j in range(4):
                    hit("sn", 12 + j, 60, 1, 0.1 + 0.077 * j)
        else:
            if bar in (8, 12):
                hit("cy", 0, 60, 12, 0.23)
            for i in (0, 6, 12):
                hit("tim", i, root, 3, 0.56)
                hit("ho", i, x, 2.6, 0.58)
                hit("ho", i, y, 2.5, 0.5)
                hit("bs", i, root, 4, 0.42)
            for j, i in enumerate([0, 3, 6, 8, 11, 14]):
                hit("ce", i, root + [12, 19, 12, 12, 19, 12][j], 2, 0.74)
                hit("sn", i, 60, 1, 0.21 if j % 3 == 0 else 0.118)
            if bar >= 12:
                hit("vs", 0, z + 12, 14.8, 0.23)
                hit("hn", 0, y, 14, 0.37)
                for i in (2, 6, 10, 14):
                    hit("tamb", i, 60, 2, 0.13)
            if bar in (11, 15):
                for j, n in enumerate(
                    [85, 88, 90, 92, 88, 90, 92, 95]
                    if bar == 11
                    else [85, 90, 92, 95, 90, 95, 95, 92]
                ):
                    hit("fl", 8 + j, n, 1, 0.57)
                    if j % 2 == 0:
                        hit("gl", 8 + j, n, 1.4, 0.15)
                    hit("hp", 8 + j, n - 12, 1, 0.49)


def variation(k, add, notes, ticks, lead, pedal, reply, echo):
    if k == 31:
        return inn_dance(add, notes, ticks)
    return chamber(k, add, notes, ticks, lead, pedal, reply, echo)


# Counts of sixteenth notes, derived from the event clock. Different pieces use
# different lengths, including the three-bar flourish and slower 3/4 cues.
UNITS = {
    1: 169,
    2: 48,
    3: 32,
    8: 256,
    10: 384,
    11: 128,
    12: 512,
    14: 384,
    24: 320,
    30: 128,
    33: 192,
    34: 256,
    36: 384,
    37: 384,
    38: 640,
    39: 384,
    40: 256,
    42: 256,
    45: 256,
    47: 256,
    49: 256,
    50: 448,
    51: 256,
    55: 512,
    60: 256,
    61: 32,
    65: 256,
    70: 384,
    71: 256,
    74: 256,
    75: 448,
    76: 256,
    77: 512,
    78: 256,
    82: 256,
    86: 512,
    87: 288,
}
PARADE = {2, 3, 11, 37, 38, 39, 40, 42, 45, 86}
DANCE = {8, 14, 34, 47, 49, 50, 51, 71}
SHADOW = {1, 30, 36, 60, 65}
# One principal colour per phrase. h harp, p pizzicato, c clarinet, f flute,
# o oboe, s strings, b horns, t trumpet, m mallets, l low strings.
COLOUR = {
    1: "hhbs",
    2: "bbtt",
    3: "tbtt",
    8: "pcof",
    10: "hcfs",
    11: "bbst",
    12: "hcfo",
    14: "mptc",
    24: "hfoc",
    30: "hlbh",
    33: "hcso",
    34: "phoc",
    36: "phlb",
    37: "bbst",
    38: "btsb",
    39: "btbs",
    40: "btsb",
    42: "lbtt",
    45: "lbts",
    47: "hpoc",
    49: "pcft",
    50: "mpco",
    51: "phcf",
    55: "hfcs",
    60: "pblb",
    61: "ffft",
    65: "hclb",
    70: "hcfs",
    71: "mpfc",
    74: "hcfb",
    75: "hcof",
    76: "hcso",
    77: "hcfs",
    78: "hfcs",
    82: "hcfs",
    86: "bltt",
    87: "hcfb",
}


def pluck(p):
    return "vp" if p >= 65 else "ap" if p >= 53 else "cp" if p >= 42 else "cb"


def bow(p, d):
    if d < 19:
        return "vn" if p >= 64 else "va" if p >= 54 else "ce" if p >= 36 else "cb"
    return "vs" if p >= 62 else "as" if p >= 54 else "cs" if p >= 36 else "bs"


def fit(p, lo, hi):
    while p > hi:
        p -= 12
    while p < lo:
        p += 12
    return p


def chamber(k, add, notes, ticks, lead, pedal, reply, echo):
    grid = UNITS[k]
    pace = ticks / grid
    march = k in PARADE
    dance = k in DANCE
    dark = k in SHADOW
    line = [(a, b, p) for a, b, c, p, v, dr in notes if v and c == lead and not dr]
    bass = [(a, b, p) for a, b, c, p, v, dr in notes if v and c == pedal and not dr]
    if k == 61:
        # Hand the rising figure around the wind desks, crescendo to a chord.
        for a, b, c, p, v, dr in notes:
            if not v:
                continue
            add("hp" if p <= 84 else "gl", a, b, p, 0.54 if p <= 84 else 0.24)
            if a < 240 or c in (1, 3):
                add("fl" if p > 78 else "ob", a, min(ticks, a + 8), p, 0.45)
            if a < 240 or c in (0, 2):
                add("cl", a, min(ticks, a + 8), p - 12, 0.48)
            if c == 0:
                add("vs", a, min(ticks, a + 47), p, 0.28)
        for n in (44, 56, 63):
            add("hn" if n > 50 else "cs", 0, ticks, n, 0.23)
        add("cy", 210, ticks, 60, 0.22)
        return
    low_line = phrase_register(line, 42, 65)
    mid_line = phrase_register(line, 55, 79)
    flute_line = phrase_register(line, 63, 88)
    cello_line = phrase_register(line, 37, 61)
    harp_line = phrase_register(line, 43, 74)
    for j, (a, b, p) in enumerate(line):
        phase = min(3, a * 4 // ticks)
        f = COLOUR[k][phase]
        d = b - a
        beat = round(a / pace)
        accent = [1, 0.77, 0.86, 0.8, 0.95, 0.73, 0.88, 0.78][beat % 8]
        w = (0.87, 0.97, 0.94, 1.08)[phase] * (
            accent if d <= 20 else 0.85 + 0.15 * accent
        )
        if j == 0 or a - line[j - 1][1] > 17:
            w *= 1.13
        low = low_line[j]
        mid = mid_line[j]
        # The written high line remains, even when its lower octave carries the tune.
        if f in "phm":
            same = (
                "hp"
                if f == "h" and 32 <= p <= 85
                else "gl"
                if f == "m" and p >= 69
                else pluck(p)
                if p < 88
                else "fl"
            )
            add(same, a, b, p, (0.52 if same == "gl" else 0.39 if p > 86 else 0.96) * w)
            if f == "h":
                sub = p - 12 if p >= 56 else p + 12
                add(pluck(sub), a, b, sub, 0.49 * w)
                if d >= 25:
                    add("cls" if 55 <= sub <= 75 else bow(sub, d), a, b, sub, 0.34 * w)
            else:
                add("hp", a, b, harp_line[j], 0.72 * w)
                if f == "p" and dance:
                    add("bn", a, b, low, 0.65 * w)
                if f == "m":
                    add(pluck(mid), a, b, mid, 0.71 * w)
        elif f in "blt":
            add(
                "fl" if p >= 84 else bow(p, d), a, b, p, (0.15 if p >= 80 else 0.29) * w
            )
            if f == "l":
                add("ce" if d < 20 else "cs", a, b, cello_line[j], 0.85 * w)
                add("bn", a, b, low, 0.69 * w)
            elif f == "b":
                add("hn" if d >= 17 else "ho", a, b, low, 0.94 * w)
                if d >= 23:
                    add(bow(low, d), a, b, low, 0.53 * w)
                    if march:
                        add("bn", a, a + 12, low, 0.39 * w)
                else:
                    add("bn" if march else "ce", a, b, low, 0.64 * w)
            else:
                if d >= 23:
                    add(bow(mid, d), a, b, mid, 0.65 * w)
                    add("tr", a, a + 16, mid, 0.52 * w)
                elif d < 10 and j % 2:
                    add("vn", a, b, mid, 0.73 * w)
                else:
                    add("tr", a, b, mid, 0.79 * w)
                if j % 2 == 0 or d >= 16:
                    add("ho", a, b, low, 0.47 * w)
        else:
            if f == "s":
                add(
                    bow(p, d) if p < 89 else "fl",
                    a,
                    b,
                    p,
                    (0.78 if p < 83 else 0.28) * w,
                )
                add(bow(low, d), a, b, low, 0.63 * w)
            else:
                n = flute_line[j] if f == "f" else mid
                desk = {"c": ("cl", "cls"), "o": ("ob", "os"), "f": ("fl", "fs")}[f][
                    d >= 21
                ]
                add(desk, a, b, n, 0.88 * w)
                if n != p:
                    add(bow(p, d) if p < 89 else "fl", a, b, p, 0.21 * w)
                if phase >= 2 and j % 2 == 0:
                    add("hp", a, b, harp_line[j], 0.45 * w)
    # Only a few old answering lines survive the new rhythm section.
    for a, b, c, p, v, dr in notes:
        if dr or not v or c == lead or c == pedal or c in echo:
            continue
        exposed = not any(x <= a < y for x, y, n in line)
        if k == 75 and c == 0:
            add(bow(p, b - a), a, b, p, 0.46)
        elif c == reply and (exposed or a > ticks * 0.44):
            n = fit(p, 56, 77)
            add("cl" if b - a < 23 else "cls", a, b, n, 0.55 if exposed else 0.34)
        elif b - a > 42 and a > ticks * 0.32 and c % 2 == 0 and p < 83:
            add(bow(p, b - a), a, b, p, 0.17)
    # Anchor every figure to the recorded bass. Use only local harmony tones
    # for the harp and offbeat chords; no fixed major/minor assumption.
    for u in range(0, grid, 16):
        a = round(u * pace)
        phase = min(3, a * 4 // ticks)
        arc = [0.83, 0.95, 0.89, 1.06][phase]

        def hit(name, i, p, d, g, pan=None, u=u, arc=arc):
            start = round((u + i) * pace)
            end = min(ticks, round((u + i + d) * pace))
            if start < end:
                add(name, start, end, p, arc * g, pan)

        def at(i, u=u):
            # The RIX clock rounds a note boundary up by as much as a tick.
            t = round((u + i) * pace) + 1
            return next((p for x, y, p in reversed(bass) if x <= t), bass[0][2])

        def tones(i, u=u, at=at):
            t = round((u + i) * pace)
            root = at(i)
            return voicing(notes, lead, pedal, echo, t, pace * 8, root)

        if march:
            # First the low drums in 3+3+2. In the reply the strings fill the gaps.
            pattern = [0, 6, 12] if k in (2, 37, 40, 86) else [0, 3, 8, 11, 14]
            if phase == 2:
                pattern = [0, 8]
            for i in pattern:
                n = fit(at(i), 33, 46)
                hit("tim", i, n, 2.7, 0.81 if i in (0, 8) else 0.52)
                hit("ce", i, n + 12, 2.3, 0.63)
                hit("bs" if i in (0, 8) else "cb", i, n, 2.8, 0.53)
                if phase != 2:
                    hit("sn", i, 60, 1, 0.25)
            if phase != 2:
                for i in [4, 10, 15]:
                    hit("ho", i, fit(at(i), 47, 60), 1.6, 0.46)
                if u % 64 == 0:
                    hit("cy", 0, 60, 9, 0.26)
            if phase in (1, 3):
                for j, i in enumerate([2, 4, 7, 10, 13, 15]):
                    toneset = tones(0 if i < 8 else 8)
                    hit("va", i, fit(toneset[j % len(toneset)], 54, 69), 1.6, 0.42)
                if (u + 16) % 64 == 0 or u + 16 == grid:
                    for i in [12, 13, 14, 15]:
                        if i not in pattern:
                            hit("sn", i, 60, 1, 0.09 + (i - 12) * 0.04)
        elif dance:
            # A jaunty off-beat answer, then a walking bass on the reprise.
            for i in [0, 6, 12] if phase < 2 else [0, 4, 8, 12]:
                n = fit(at(i), 32, 45)
                hit("cb", i, n, 2.8, 0.89)
                hit("cp" if phase < 2 else "bn", i, n + 12, 1.8, 0.63)
            for i in [3, 10, 14] if k in (49, 8, 51) else [2, 7, 10, 15]:
                chord = tones(i // 8 * 8)
                hit("ap", i, fit(chord[0], 53, 65), 1.3, 0.63)
                hit("vp", i, fit(chord[-1], 65, 77), 1.5, 0.49)
                if phase >= 1:
                    hit("ho", i, fit(chord[-1], 48, 60), 1.4, 0.4)
            if phase >= 2:
                hit("tri", 0, 60, 4, 0.08)
                for i in [4, 12]:
                    hit("sn", i, 60, 1, 0.15)
        else:
            for i in (0, 8):
                chord = tones(i)
                n = fit(chord[0], 31, 45)
                hit("cb" if phase == 0 else "bs", i, n, 7.6, 0.62)
                if dark:
                    hit("tim", i, n, 3, 0.42)
                    hit("cs", i, n + 12, 6.8, 0.34)
                if phase in (1, 3):
                    hit("as", i, fit(chord[-1], 54, 67), 7.7, 0.27)
                pattern = (
                    [0, 3, 6]
                    if dark
                    else [0, 1, 2, 4, 6]
                    if k in (24, 55, 75, 87)
                    else [0, 2, 3, 5, 7]
                )
                if phase == 2:
                    pattern = [0, 4]
                arp = sorted(
                    set(
                        [n + 12]
                        + [fit(p, n + 15, n + 24) for p in chord[1:]]
                        + [n + 24]
                    )
                )
                for j, l in enumerate(pattern):
                    key = arp[[0, 1, -1, -2, 1][j]]
                    hit(
                        "hp",
                        i + l,
                        key,
                        3.5,
                        [0.58, 0.52, 0.51, 0.43, 0.34][j],
                        -0.45 if i == 0 else 0.27,
                    )
                if not dark and phase in (1, 3) and i == 8:
                    hit("gl", i + 4, fit(chord[0], 74, 86), 3, 0.1)
