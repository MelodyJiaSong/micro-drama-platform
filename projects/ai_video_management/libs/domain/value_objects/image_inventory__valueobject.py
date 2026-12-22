"""Score visual observations against frozen labels, independently of the sample decision."""
from .observation_grade__valueobject import observed

SIDES = ("before", "after")
USES = {"plate_people": "clean_plate", "board_people": "storyboard", "board_colors": "storyboard"}
KINDS = ("storyboard", "realistic", "mixed", "environment", "other", "unknown")
COUNTS = ("real_people", "mannequins")
FACTS = ("image_kind", *COUNTS)


def dimensions(profile):
    return (*FACTS, "colors") if profile == "board_colors" else FACTS


def check_frame(frame, reference=False):
    if not isinstance(frame, dict) or set(frame) != {*FACTS, "colors", "file" if reference else "evidence"}:
        raise ValueError("每格只收类型、真人数、白模数、白模颜色和依据")
    kind, colors = frame["image_kind"], frame["colors"]
    if kind not in KINDS or not isinstance(colors, list) or any(c not in ("蓝", "灰", "紫", "其他") for c in colors):
        raise ValueError("图片类型或白模颜色无效")
    for k in COUNTS:
        n = frame[k]
        if n is not None and (type(n) is not int or n < 0):
            raise ValueError("人数必须是非负整数或 null")
    if reference:
        r, m = (frame[k] for k in COUNTS)
        if (None in (r, m) or len(colors) != m or kind != (
                "mixed" if r and m else "realistic" if r else "storyboard" if m else "environment")):
            raise ValueError("参考标注的分类、人数和颜色不一致")
    elif not isinstance(frame["evidence"], str) or not frame["evidence"].strip():
        raise ValueError("缺少逐图观察依据")


def matches(actual, target, key):
    value = actual[key]
    if value is None or value == "unknown":
        return None
    if key == "colors":
        if len(value) != actual["mannequins"]:
            return None
        return sorted(value) == sorted(target[key])
    return value == target[key]


def level(values):
    if None in values:
        return observed(None, "存在未确认的观察")
    n = sum(values)
    return observed(2 if n == len(values) else int(n > 0), f"{n} 项吻合，共 {len(values)} 项")


def inventory_observations(profile, data, ref):
    if ref["use"] != USES[profile] or not isinstance(data, dict) or set(data) != set(SIDES):
        raise ValueError("用途或正负样本不匹配")
    facts = {k: [] for k in dimensions(profile)}
    samples = {}
    for side in SIDES:
        frames = data[side]
        if not isinstance(frames, list) or len(frames) != len(ref[side]):
            raise ValueError("逐格观察不完整")
        checks = []
        for i, frame in enumerate(frames):
            check_frame(frame)
            for key in facts:
                # Judge the observer against each image's label, never the desired count.
                facts[key].append(matches(frame, ref[side][i], key))
                # Both groups have the same intended use and per-slot requirements.
                checks.append(matches(frame, ref["after"][i], key))
        samples[side] = {"accepted": None if None in checks else all(checks), "frames": frames}
    facts["detection"] = [None if samples[s]["accepted"] is None else
                          samples[s]["accepted"] == (s == "after") for s in SIDES]
    return {key: level(values) for key, values in facts.items()}, samples


def check_reference(profile, ref):
    if (set(ref) != {"use", *SIDES} or not all(isinstance(ref[s], list) and ref[s] for s in SIDES)
            or len(ref["before"]) != len(ref["after"])):
        raise ValueError("正负样本必须逐格对应")
    for side in SIDES:
        for frame in ref[side]:
            check_frame(frame, reference=True)
    for frame in ref["after"]:
        expected = "environment" if USES[profile] == "clean_plate" else "storyboard"
        if frame["image_kind"] != expected or (profile == "board_colors" and sorted(frame["colors"]) != sorted(["蓝", "灰"])):
            raise ValueError("正例与用途要求不符")
    data = {side: [{**{k: v for k, v in f.items() if k != "file"}, "evidence": f["file"]}
                   for f in ref[side]] for side in SIDES}
    evidence, _ = inventory_observations(profile, data, ref)
    if evidence["detection"]["level"] != 2:
        raise ValueError("负例未覆盖预期缺陷")
