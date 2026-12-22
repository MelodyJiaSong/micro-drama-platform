"""Inn music. Revoice the supplied Track31 session against the 70 Hz game lead."""

import math


def inn(add, notes, ticks, free):
    roots = "ccbbccbcecbbecbb"
    harm = {"c": (37, 52, 56, 59), "b": (35, 52, 54, 61), "e": (40, 56, 59, 64)}
    accent = [
        1,
        0.71,
        0.83,
        0.74,
        0.94,
        0.73,
        0.9,
        0.79,
        1,
        0.74,
        0.88,
        0.82,
        0.98,
        0.75,
        0.89,
        0.83,
    ]
    arc = [
        0.89,
        0.85,
        0.88,
        0.83,
        0.99,
        0.95,
        1,
        1.03,
        1,
        0.96,
        0.99,
        0.95,
        1.05,
        1.04,
        1.06,
        1.09,
    ]
    for a, b, c, n, vel, drum in notes:
        if not vel:
            continue
        bar, i = divmod(round(a * 256 / ticks), 16)
        v = arc[bar] * accent[i]
        if c == 0:
            if bar < 8:
                v *= 1 + 0.09 * math.sin(i * 0.48)
                reply = bar in (2, 3, 6)
                add("fl", a, b, n, (0.42 if reply else 0.77) * v)
                add(
                    "ob" if reply else "cl", a, b, n - 12, (0.78 if reply else 0.54) * v
                )
                if bar >= 4 or i in (0, 4, 6, 12):
                    add("vn", a, b, n - 12, (0.7 if bar >= 4 else 0.37) * v)
                if i in (0, 6, 14) or (bar in (1, 5) and i == 4):
                    add("gl", a, b, n, 0.155 * v)
                if free and i in (0, 4, 6, 10, 12, 14) and bar not in (2, 6):
                    add("vp", a, b, n - 5, 0.34 * v)
            else:
                w = v * (1.1 if i in (6, 12) else 0.95)
                add("fl", a, b, n, (0.69 if bar not in (11, 15) else 0.33) * w)
                add("vn", a, b, n - 12, 0.87 * w)
                if i < 12:
                    add("vp", a, b, n - 12, 0.36 * w)
                if i % 2 == 0:
                    add("cl", a, b, n - 12, 0.51 * w)
                    add("tr" if bar >= 12 else "ob", a, b, n - 12, 0.33 * w)
                if bar in (9, 10, 13, 14) and i in (6, 8, 12, 14):
                    add("gl", a, b, n, 0.12 * v)
        elif not free:
            if c == 1:
                add("vp", a, b, n, 0.095 * v)
            if c == 2:
                add("fl", a, b, n, 0.74 * v)
                add("hp", a, b, n - 12, 0.55 * v)
                add("gl", a, b, n, 0.2 * v)
            if c == 3:
                add("vp" if bar < 8 else "vn", a, b, n, 0.29 * v)
            if c == 4:
                add("cb", a, b, n - 12, 0.81 * v if i % 2 == 0 else 0.37 * v)
                add("cp" if bar < 8 else "ce", a, b, n, 0.69 * v)
                if bar >= 4 and (i % 4 == 0 or bar >= 8):
                    add("bn", a, b, n, 0.37 * v)
            if c == 5:
                add("sn", a, b, 60, (0.077 if bar < 8 else 0.14) * v)
            if c == 6:
                add(
                    "tamb" if drum else "ap" if n > 53 else "ce",
                    a,
                    b,
                    n,
                    (0.07 if drum else 0.28) * v,
                )
            if c == 7:
                add("as" if bar < 8 or n > 66 else "hn", a, b, n, 0.21 * v)
            if c == 8:
                add("vs", a, b, n, 0.19 * v)
    if not free:
        return

    def play(k, t, p, d, v, pan=None):
        a = round(t * ticks / 256)
        b = min(ticks, round((t + d) * ticks / 256))
        add(k, a, b, p or 60, v, pan)

    for bar in range(16):
        u = bar * 16
        root, x, y, z = harm[roots[bar]]
        power = arc[bar]
        # Pedal and answering figures
        for j in range(8):
            i = 2 * j
            t = u + i
            w = power * [1, 0.79, 0.88, 0.82, 0.99, 0.79, 0.86, 0.75][j]
            n = root + 7 * (j % 2)
            play("cb", t, n, 1.9, 0.81 * w if bar < 8 else 0.73 * w)
            play("cp" if bar < 8 else "ce", t, n + 12, 1.85, 0.69 * w)
            if bar >= 4 and (j % 2 == 0 or bar >= 8):
                play("bn", t, n + 12, 1.7, 0.36 * w)
            if bar < 8:
                if j % 2:
                    play("ap", t, y + 12, 1.38, 0.32 * w)
                    play("hp", t, 61, 1.6, 0.27 * w)
                if j in [0, 4]:
                    play("hp", t, root + 24, 3.4, 0.4 * w)
            else:
                play(
                    "va", t, [x, y, z, y][j % 4] + (12 if x < 56 else 0), 1.63, 0.45 * w
                )
                if j % 2 == 1:
                    play("ho", t, y, 1.6, 0.37 * w)
                    play("ap", t, z + 12, 1.4, 0.27 * w)
                if j in [2, 6]:
                    play("sn", t, 0, 1, 0.128 * w)
                if j in [0, 4] and bar >= 12:
                    play("tim", t, root + 12 if root < 36 else root, 3, 0.29 * w)
        if bar in [1, 3, 5, 7]:
            resp = [8, 9, 10, 11, 12, 14, 15] if bar in [1, 5] else [8, 9, 10, 11, 12]
            for j, i in enumerate(resp):
                v = [0.69, 0.49, 0.75, 0.56, 0.83, 0.58, 0.64][j]
                play("vp", u + i, 73, 1.05, v)
                play("cl", u + i, 73, 1.04, v * 0.54)
                play("ap", u + i, 68 if bar != 3 else 66, 1, 0.48 * v)
            if bar in [3, 7]:
                for j, n in enumerate([54, 59, 63] if bar == 3 else [56, 61, 64]):
                    play("hp", u + 12 + j, n, 2, 0.38)
        if bar in [0, 2, 4, 6, 8, 10, 12, 14]:
            play("tri", u, 0, 4, 0.067)
        if bar >= 2:
            play("as", u, x, 15.5, 0.16 if bar < 8 else 0.17)
            play("vs", u, y + 12, 15.5, 0.15, pan=-0.21)
        if bar >= 4:
            play("cs", u, root + 12, 14.9, 0.21 if bar < 8 else 0.27)
        if bar >= 8:
            play("hn", u, y, 7.55, 0.26)
            play("hn", u + 8, z if bar != 15 else 63, 7.2, 0.25)
            play("vs", u, z + 12, 7.6, 0.14)
            if bar in [8, 12]:
                play("cy", u, 0, 11, 0.176)
                play("tim", u, 40, 4, 0.48)
            if bar in [11, 15]:
                run = (
                    [85, 88, 90, 92, 88, 90, 92, 95]
                    if bar == 11
                    else [85, 90, 92, 95, 90, 95, 95, 92]
                )
                for j, n in enumerate(run):
                    play("fl", u + 8 + j, n, 1, 0.56 + 0.042 * j, pan=-0.17)
                    play("hp", u + 8 + j, n - 12, 1.65, 0.4 + 0.03 * j)
                    play("gl", u + 8 + j, n, 2, 0.21)
                    if j >= 4:
                        play("sn", u + 8 + j, 0, 1, 0.068 + 0.019 * (j - 4))
        if bar == 7:
            for j in range(4):
                play("sn", u + 12 + j, 0, 1, 0.045 + 0.029 * j)
            play("tim", u + 12, 37, 3, 0.22)
            play("tim", u + 14, 44, 2, 0.27)
