"""Regenerate the existing series' per-scene register. No rendering or remote calls.

Run match_series.py first to verify the original videos against the current films,
then build_series.py. Pass --navigation to register pages after UI delivery.
This also reconciles the full series, including the independent EP01 edit,
against the final paid service responses. Run verify_series.py against the UI.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

from series_edits import bounds, picture_edits
from series_files import CACHE, FILMS, ROOT, D, E, P, read, sources, write
from series_takes import H, collect, preview, shot_key
from verify_billing import verify_billing

NAME = "仙剑奇侠传"
NAV = D / "2_世界观人设/_internal/review_navigation.json"
ARCS = {f"ep{i:02}": f"ep{i:02}_arc_v{8 if i in (3, 4) else 7}" for i in range(2, 11)}
ARCS["extra"] = "river_to_tower"
CROSS, LAND, GROVE, LOTUS, SCREEN, GUARD = FILMS
EXTRA_CUTS = {
    "134b": "试剪 134B",
    "134": "试剪 134A",
    "132": "荷叶水阵 132",
    "131": "荷叶水阵 131",
    "130": "荷叶水阵 130",
    "128": "荷叶水阵 128",
    "126_opening": "开场试剪 126",
    "115": "荷叶水阵 115",
}
FAMILY_LABEL = {
    "crossing": "为婶求药",
    "current": "林战 111 · 荷叶水阵 133",
    "landfall": "仙灵岛 · 整集剪辑",
    "screen": "登岸至荷池 · 旧剪辑",
    "guard": "林中突围 · 旧剪辑",
    "wide": "林战远景 · 试拍",
    "board": "分镜预演",
    "script": "影视改编分镜",
}
SCENE_CHECKS = read(ROOT / "series_checks.json")
FILMING = {
    s["id"] + "_" + shot["id"]: shot
    for s in read(E / "filming.json")["content"]["scenes"]
    for shot in s["shots"]
}
PROMPTS = {
    p["id"].removeprefix("ep1_"): p
    for s in read(E / "prompts.json")["content"]["scenes"]
    for p in s.get("shots", [])
}
PLAN = {
    shot_key(x): (name, x)
    for name in ARCS.values()
    for x in preview(name, True)["items"]
}
assert len(PLAN) == sum(len(preview(n, True)["items"]) for n in ARCS.values())


@lru_cache(None)
def metadata(name, audio):
    doc = preview(name, audio)
    file = Path(doc["audio" if audio else "video"])
    digest = H(file)
    if not audio:
        assert digest == doc["sha256"], name
    return {
        "path": (P / name).as_posix(),
        "title": doc["title"],
        "sha": digest,
        "audio" if audio else "video": file.as_posix(),
    }


@lru_cache(None)
def images(name, audio):
    return {shot_key(s): s for s in preview(name, audio)["items"]}


def title(text):
    return re.sub(
        r"^(?:[SG]\d+\s*[· ]*\s*)?(?:(?:st|镜头\s*)\d+\s*[· ]*\s*)?",
        "",
        text,
        flags=re.IGNORECASE,
    ).strip()


def variant_plan(family, key):
    if family == "script":
        return None
    if family == "wide":
        name = "ep03_grove_oval"
        ordinal = [shot_key(x) for x in preview("ep03_grove_wide_take")["items"]].index(
            key
        )
        return name, True, preview(name, True)["items"][ordinal]
    if family == "landfall" or (
        family == "crossing" and 23 <= int(key.split("_")[0][1:]) <= 27
    ):
        name = "ep03_breeze_ly45"
        if key in images(name, False):
            return name, False, images(name, False)[key]
    if family in ("crossing", "landfall", "board"):
        if key in PLAN:
            name, source = PLAN[key]
            return name, True, source
        return None
    use = {"screen": ["ep03_grove_boards"], "guard": ["ep03_grove_guard"]}.get(family)
    if use is None:
        use = (
            ["ep03_grove_guard109", "ep03_grove_action108"]
            if (
                key.startswith(("s31_", "s32_"))
                or key.startswith("s33_")
                and int(key.split("st")[-1]) <= 15
            )
            else ["ep03_lotus114", "ep03_lotus_photo127"]
        )
    for name in use:
        audio = not (P / name / "preview.json").is_file()
        if key in images(name, audio):
            return name, audio, images(name, audio)[key]
    return None


def reference_images(item, raw):
    paths = {}
    for pack in item.get("referencePacks", []):
        for r in pack.get("images", []):
            if r.get("path") and Path(r["path"]).is_file():
                paths[r["path"]] = {
                    "path": r["path"],
                    "name": r.get("name") or pack["label"],
                    "role": r.get("role", ""),
                }
    for r in raw.get("refs", []):
        if r.get("kind") == "image" and r.get("path") and Path(r["path"]).is_file():
            paths.setdefault(
                r["path"],
                {"path": r["path"], "name": r["key"], "role": r.get("role", "")},
            )
    return list(paths.values())


def serialize_board(media, selection):
    name, audio, s = selection
    media[name] = metadata(name, audio)
    assert s["end"] > s["t"]
    record = {
        "media": name,
        "scene": s["chapter"],
        "shot": s["shot"],
        "start": s["t"],
        "end": s["end"],
        "image": s.get("image", ""),
    }
    if audio:
        record["frames"] = [
            {"t": x["t"], "image": x["image"]}
            for x in s.get("frames", [])
            if "t" in x and x.get("image") and Path(x["image"]).is_file()
        ]
    return record


def make_books(data, edits):
    # A revision may span several delivered files. Keep only the chosen revision
    # when attributing usage. Never charge a repeated download or an overlap again.
    families = {
        "crossing": [CROSS],
        "current": [GROVE, LOTUS],
        "landfall": [LAND],
        "screen": [SCREEN],
        "guard": [GUARD],
        "wide": [],
        "board": [],
        "script": [],
    }
    for tail in EXTRA_CUTS:
        name = "ep03_lotus_take" + tail
        if name in edits:
            families["r" + tail] = [GROVE, name]
    cuts = {}
    for family, names in families.items():
        bykey = defaultdict(list)
        for name in names:
            source = preview(name)
            for r, t in zip(edits[name], source["items"], strict=True):
                assert r["key"] == shot_key(t) and (r["start"], r["end"]) == bounds(t)
                bykey[r["key"]].append((name, r, t))
        cuts[family] = bykey
    plans = defaultdict(lambda: defaultdict(list))
    for k, t in data.items():
        for key in t["keys"]:
            plans[t["family"]][key].append(k)
    used = {
        fam: {
            span["take"]
            for parts in group.values()
            for _, r, _ in parts
            for span in r["ranges"]
        }
        for fam, group in cuts.items()
    }
    # The first two deliveries share the S31 crossing and several flashbacks.
    used["landfall"] |= used["crossing"]
    used["crossing"] |= used["landfall"]
    return cuts, plans, used


def build_variant(scene, part, family, catalog, db, books):
    cuts, plans, usage = books
    key_prefix = scene + "_"
    is_extra = family.startswith("r")
    origin = "current" if is_extra else family
    keys = [k for k in cuts[family] if k.startswith(key_prefix)]
    if is_extra and not any(
        name != GROVE for k in keys for name, *_ in cuts[family][k]
    ):
        return None
    if origin in ("screen", "guard") and not keys:
        return None
    if origin == "wide" and not any(k.startswith(key_prefix) for k in plans[origin]):
        return None
    if origin in ("crossing", "landfall", "board"):
        for k in PLAN:
            if k.startswith(key_prefix) and (
                scene != "s31" or (k == "s31_st1") == (part == "ep02")
            ):
                keys.append(k)
    if family == "script" or (
        family in ("crossing", "board", "landfall") and not 31 <= int(scene[1:]) <= 38
    ):
        keys.extend(k for k in FILMING if k.startswith(key_prefix))
    keys.extend(k for k in plans[origin] if k.startswith(key_prefix))
    if origin == "current":
        for board_name in ("ep03_lotus114", "ep03_lotus_photo127"):
            keys.extend(
                k for k in images(board_name, False) if k.startswith(key_prefix)
            )
    keys = list(dict.fromkeys(keys))
    if scene == "s31" and family == "landfall":
        keys = [k for k in keys if k != "s31_st1"]
    if not keys:
        return None
    name = EXTRA_CUTS[family[1:]] if is_extra else FAMILY_LABEL[family]
    if family == "current" and scene != "s33":
        name = "林战 111" if int(scene[1:]) < 33 else "荷叶水阵 133"
    has_edit = bool(cuts[family])
    records = []
    refs = {}
    backgrounds = {}
    for key in keys:
        st = key.split("_")[-1]
        targets = cuts[family].get(key, [])
        ix = targets[0][2] if targets else {}
        clips = []
        applied = []
        for source, row, item in targets:
            catalog[source] = metadata(source, False)
            clips.append(
                {
                    "media": source,
                    "start": row["start"],
                    "end": row["end"],
                    "shot": item["shot"],
                    "image": item.get("image", ""),
                    "ranges": row["ranges"],
                }
            )
            applied.extend(s["take"] for s in row["ranges"])
        applied = list(dict.fromkeys(applied))
        choices = list(dict.fromkeys(plans[origin].get(key, []) + applied))
        for k in choices:
            refs[k] = db[k]
        selection = variant_plan(origin, key)
        plan = selection[2] if selection else {}
        current = (
            FILMING.get(key, {}) if origin not in ("screen", "guard", "wide") else {}
        )
        raw = (
            PROMPTS.get(key, {})
            if not choices and origin in ("crossing", "landfall", "board", "script")
            else {}
        )
        draft = title(
            ix.get("title", "") or plan.get("title", "") or current.get("point", "")
        )
        details = (
            ix.get("detail")
            or ix.get("note")
            or plan.get("detail")
            or current.get("action", "")
        )
        row = {
            "id": st,
            "title": draft or details[:32] or st.upper(),
            "detail": details,
            "subtitle": ix.get("subtitle") or plan.get("subtitle", ""),
            "used": applied,
            "other": [k for k in choices if k not in applied],
            "clips": clips,
        }
        if selection:
            row["board"] = serialize_board(catalog, selection)
        if raw.get("text"):
            row["draft"] = raw["text"]
        pictures = reference_images(plan, raw)
        if not choices and pictures:
            row["references"] = pictures
        if not selection and not choices and not details:
            raise AssertionError((family, key, "缺少来源"))
        for k in choices:
            for ref in db[k]["refs"]:
                if ref["kind"] == "image" and (
                    "/background/" in ref["path"]
                    or re.search(
                        "净景|空景|场景外观|环境底图|场景参考",
                        ref["role"] + ref["name"],
                    )
                ):
                    backgrounds.setdefault(
                        ref["sha"],
                        {"image": ref["snapshot"], "name": ref["name"], "shots": set()},
                    )["shots"].add(st)
        for p in pictures:
            if "/background/" in p["path"] or "场景净景" in p["role"]:
                backgrounds.setdefault(
                    H(p["path"]),
                    {"image": p["path"], "name": p["name"], "shots": set()},
                )["shots"].add(st)
        records.append(row)
    # A storyboard still is explicitly labelled when no clean environment plate exists.
    if not backgrounds:
        for row in records:
            image = row.get("board", {}).get("image") or next(
                (c["image"] for c in row["clips"] if c["image"]), None
            )
            if image and image not in backgrounds:
                backgrounds[image] = {
                    "image": image,
                    "name": row["id"].upper() + " 分镜参考",
                    "shots": {row["id"]},
                }
                if len(backgrounds) == 3:
                    break
    bg = [
        {**x, "shots": sorted(x["shots"], key=lambda s: int(s[2:]))}
        for x in backgrounds.values()
    ]
    checks = SCENE_CHECKS[scene]
    if scene == "s31" and family == "crossing":
        checks = [
            "船头驶离码头的方向与风浪一致，检查张四掌橹位置和逍遥随身的刀、包袱。"
        ]
    return {
        "id": family,
        "title": name,
        "reviewed": has_edit,
        "shots": records,
        "backgrounds": bg,
        "checks": checks,
        "adopted": sorted(usage[family].intersection(refs)),
    }


def register_pages(scenes):
    current = NAV.read_bytes()
    book = json.loads(current)
    assert book["episode"] == E.as_posix()
    first = [s for s in book["shotScenes"] if not s.get("part")]
    assert [s["id"] for s in first] == [f"s{i}" for i in range(1, 7)]
    registered = []
    for entry in scenes:
        page = {k: entry[k] for k in ("id", "part", "title")}
        sheet = read(ROOT / "series" / f"{page['part']}_{page['id']}.json")
        cuts = {}
        for version in sheet["variants"]:
            for s in version["shots"]:
                for c in s["clips"]:
                    cuts.setdefault(sheet["media"][c["media"]]["sha"], version["id"])
        if cuts:
            page["cuts"] = dict(sorted(cuts.items()))
        registered.append(page)
    book["shotScenes"] = first + registered
    assert NAV.read_bytes() == current
    write(NAV, book)
    saved = read(NAV)
    assert {k: v for k, v in saved.items() if k != "shotScenes"} == {
        k: v for k, v in json.loads(current).items() if k != "shotScenes"
    }


def bind_history(variants, data, usage):
    # Payment history belongs to the (episode, scene, shot) address. When a
    # later cut drops or replaces a shot, the older receipts must remain
    # inspectable. Do not carry the adoption mark across cuts.
    charges = defaultdict(list)
    for version in variants:
        for row in version["shots"]:
            for k in row["used"] + row["other"]:
                if (
                    data[k].get("singleShot") == row["id"]
                    and data[k]["credits"] > 0
                    and k not in charges[row["id"]]
                ):
                    charges[row["id"]].append(k)
    for version in variants:
        for row in version["shots"]:
            previous = set(row["used"] + row["other"])
            row["other"].extend(k for k in charges[row["id"]] if k not in previous)
        candidates = {k for row in version["shots"] for k in row["used"] + row["other"]}
        version["adopted"] = sorted(usage[version["id"]].intersection(candidates))


def build(data, edits, publish=False):
    assert {sid for _, _, sid, _ in sources()} == {t["submit"] for t in data.values()}
    assert all(r.get("snapshot") for t in data.values() for r in t["refs"])
    books = make_books(data, edits)
    all_refs = set()
    output = []
    shots = set()
    master = {
        s["id"]: title(s["title"])
        for a in ARCS.values()
        for s in preview(a, True)["chapters"]
    }
    full = {
        c["id"]: title(c["title"])
        for k in (LAND, GROVE, LOTUS, CROSS)
        for c in preview(k)["chapters"]
    }
    for scene in sorted(master, key=lambda s: int(s[1:])):
        n = int(scene[1:])
        chapter = next(
            k
            for k, a in ARCS.items()
            if scene in [s["id"] for s in preview(a, True)["chapters"]]
        )
        for part in ["ep02", "ep03"] if n == 31 else ["ep02" if n < 31 else chapter]:
            if part == "ep02":
                families = ["crossing"]
            elif part == "ep03" and n < 39:
                families = [
                    "current",
                    *["r" + k for k in EXTRA_CUTS if "ep03_lotus_take" + k in edits],
                    "landfall",
                    "guard",
                    "screen",
                    "wide",
                ]
                if n in (32, 33, 34):
                    families.append("script")
            elif part == "ep03":
                families = ["landfall"]
            else:
                families = ["board"]
            catalog = {}
            variants = []
            for family in families:
                edition = build_variant(scene, part, family, catalog, data, books)
                if edition:
                    variants.append(edition)
            assert variants, scene
            refs = {
                k for v in variants for x in v["shots"] for k in x["used"] + x["other"]
            }
            originals = {
                k: {a: v for a, v in data[k].items() if a not in ("family", "keys")}
                for k in sorted(refs)
            }
            for k, take in originals.items():
                if take.get("singleShot") and data[k]["keys"] != [
                    scene + "_" + take["singleShot"]
                ]:
                    # A reused clip must never charge another scene's identically numbered shot.
                    del take["singleShot"]
                elif not take.get("singleShot"):
                    take.pop("singleShot", None)
            bind_history(variants, originals, books[2])
            for edition in variants:
                for row in edition["shots"]:
                    if not row["used"]:
                        # An uncut original must explicitly name the shot in the
                        # submitted plan. Never infer this from its group name.
                        for k in row["other"]:
                            assert scene + "_" + row["id"] in data[k]["keys"], (
                                scene,
                                row["id"],
                                k,
                            )
            all_refs.update(refs)
            shots.update(
                scene + "_" + row["id"] for v in variants for row in v["shots"]
            )
            heading = (
                "风雨出海"
                if n == 31 and part == "ep02"
                else ("登岛入林" if n == 31 else full.get(scene) or master[scene])
            )
            entry = {"id": scene, "title": heading, "part": part}
            epname = {
                "ep02": "第 2 集 · 为婶求药",
                "ep03": "第 3 集 · 仙灵岛",
                "extra": "未分集预演 · 西厢至锁妖塔",
            }.get(part) or preview(ARCS[part], True)["title"]
            sheet = dict(
                schema=2,
                episode=E.as_posix(),
                name=NAME,
                partTitle=epname,
                fps=24,
                **entry,
                variants=variants,
                media=catalog,
                takes=originals,
            )
            rev = hashlib.sha256(
                json.dumps(sheet, ensure_ascii=False, sort_keys=True).encode()
            ).hexdigest()
            sheet["revision"] = rev
            output.append(
                {**entry, "revision": rev, "count": len(variants[0]["shots"])}
            )
            write(ROOT / "series" / f"{part}_{scene}.json", sheet)
    assert set(PLAN) <= shots, set(PLAN) - shots
    assert {k for k in FILMING if int(k.split("_")[0][1:]) > 6} <= shots
    assert all_refs == set(data), [(k, data[k]["group"]) for k in set(data) - all_refs]
    write(
        ROOT / "series.json", {"schema": 2, "episode": E.as_posix(), "scenes": output}
    )
    print(
        "场页",
        len(output),
        "分镜",
        len(PLAN),
        "首选镜头",
        sum(s["count"] for s in output),
        "原片",
        len(all_refs),
        "积分",
        sum(t["credits"] for t in data.values()),
    )
    if publish:
        register_pages(output)
        verify_billing()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--navigation", action="store_true")
    parser.add_argument(
        "--checked-cache",
        action="store_true",
        help="Use previously verified source / edit inputs",
    )
    options = parser.parse_args()
    if options.checked_cache:
        registry = read(CACHE / "registry.json")
        timelines = read(CACHE / "edits.json") | read(CACHE / "extra.json")
    else:
        registry = collect()
        timelines = {k: picture_edits(registry, k) for k in FILMS}
        more = {
            ("ep03_lotus_take" + tail): picture_edits(
                registry, "ep03_lotus_take" + tail
            )
            for tail in EXTRA_CUTS
        }
        write(CACHE / "edits.json", timelines)
        write(CACHE / "extra.json", more)
        timelines.update(more)
    build(registry, timelines, options.navigation)
