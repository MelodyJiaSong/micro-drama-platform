"""No model, files, prompts or raw evidence in the final decision."""
from fractions import Fraction
import re

MODES = {"pair", "count", "review", "structure", "dialogue", "video", "composition", "inspection"}


def validate_policy(policy):
    if (set(policy) != {"mode", "threshold", "dimensions"} or policy["mode"] not in MODES
            or type(policy["threshold"]) is not int or not 0 < policy["threshold"] <= 100):
        raise ValueError("评分流程或通过线无效")
    dims = policy["dimensions"]
    if not isinstance(dims, list) or len(dims) < 2:
        raise ValueError("至少两个观察维度")
    seen, names = set(), set()
    for d in dims:
        if (set(d) != {"id", "name", "observe", "weight", "critical", "anchors"}
                or not re.fullmatch("[a-z][a-z0-9_-]+", d["id"])
                or d["id"] in seen or d["name"].strip() in names
                or type(d["weight"]) is not int or d["weight"] <= 0 or type(d["critical"]) is not bool
                or not isinstance(d["anchors"], list) or len(d["anchors"]) != 3
                or len({v.strip() for v in d["anchors"]}) != 3
                or any(not isinstance(v, str) or len(v.strip()) < 2 or re.search(r"待补|占位|TBD|TODO", v, re.I)
                       for v in [d["name"], d["observe"], *d["anchors"]])):
            raise ValueError("须声明独立观察、权重、关键性和三个不同的等级依据")
        seen.add(d["id"])
        names.add(d["name"].strip())
    if sum(d["weight"] for d in dims) != 100 or not any(d["critical"] for d in dims):
        raise ValueError("权重须合计 100 且包含关键项")


def points_for(policy, observations):
    """The only grade inputs are observed levels with evidence. No supplied score is accepted."""
    validate_policy(policy)
    if set(observations) != {d["id"] for d in policy["dimensions"]}:
        raise ValueError("观察维度缺失或多余")
    points = {}
    for dim in policy["dimensions"]:
        item = observations[dim["id"]]
        if (set(item) != {"level", "evidence"} or not isinstance(item["evidence"], str)
                or not item["evidence"].strip()):
            raise ValueError("必须保留观察依据或缺证原因")
        level = item["level"]
        if level is not None and (type(level) is not int or level not in (0, 1, 2)):
            raise ValueError("非法观察等级")
        points[dim["id"]] = None if level is None else Fraction(level * dim["weight"], 2)
    return points


def decide(points, weights, critical, threshold):
    """Independent gate. Accept only numbers, dimension keys and the fixed decision rule."""
    if (points.keys() != weights.keys() or not critical or not critical <= weights.keys()
            or type(threshold) is not int or not 0 < threshold <= 100
            or any(type(w) is not int or w <= 0 for w in weights.values()) or sum(weights.values()) != 100):
        raise ValueError("裁决输入不完整")
    for key, pts in points.items():
        if pts is not None and (type(pts) not in (int, Fraction) or pts not in (0, Fraction(weights[key], 2), weights[key])):
            raise ValueError("非法维度分数")
    if None in points.values():
        return {"status": "inconclusive", "score": None}
    total = sum(points.values())
    passed = total >= threshold and all(points[k] == weights[k] for k in critical)
    return {"status": "pass" if passed else "fail", "score": float(total)}


def assess(policy, observations):
    pts = points_for(policy, observations)
    dims = policy["dimensions"]
    decision = decide(pts, {d["id"]: d["weight"] for d in dims},
                      {d["id"] for d in dims if d["critical"]}, policy["threshold"])
    return {**decision, "threshold": policy["threshold"], "dimensions": [
        {"id": d["id"], "name": d["name"], "max": d["weight"], "critical": d["critical"],
         "points": float(pts[d["id"]]) if pts[d["id"]] is not None else None, **observations[d["id"]]}
        for d in dims]}


def observed(level, evidence):
    return {"level": level, "evidence": evidence}


def pair_observations(attempts):
    if (len(attempts) != 2 or any(set(a) != {"before", "after"} or
            any(type(v) is not bool for v in a.values()) for a in attempts)):
        raise ValueError("须提交两次完整的正负例观察")
    return {
        "rejection": observed(sum(not a["before"] for a in attempts), str([a["before"] for a in attempts])),
        "acceptance": observed(sum(a["after"] for a in attempts), str([a["after"] for a in attempts])),
        "repeat": observed(sum(attempts[0][s] == attempts[1][s] for s in ("before", "after")), str(attempts)),
    }


def count_observations(samples, reference):
    """A blind inventory has no oracle. Compare its raw counts and locations after collection."""
    if set(samples) != {"before", "after"}:
        raise ValueError("须同时提交两组原始观察")
    facts = {}
    for key in ("before", "after"):
        raw = samples[key]
        if (set(raw) != {"objects", "observation"} or not isinstance(raw["objects"], list)
                or not isinstance(raw["observation"], str) or not raw["observation"].strip()):
            raise ValueError("只能提交物件清单和可见证据")
        rows = [o for o in raw["objects"] if re.search(r"(?:白|乳|瓷|釉).*壶", o["name"])]
        if len(rows) != 1 or rows[0].get("count") is None:
            return {k: observed(None, "未唯一识别白釉壶或数量未知") for k in
                    ("facts", "grounding", "consistency", "detection")}, {}
        row = rows[0]
        n, points = row["count"], row["points"]
        if (set(row) != {"name", "count", "points"} or type(n) is not int or n < 0
                or not isinstance(points, list) or any(not isinstance(p, list) or len(p) != 2
                    or any(type(v) is not int for v in p) or not (0 <= p[0] < 1280 and 0 <= p[1] < 720)
                    for p in points)):
            raise ValueError("计数或像素点无效")
        boxes = reference[key]
        hits = sum(any(x1 <= x <= x2 and y1 <= y <= y2 for x, y in points) for x1, y1, x2, y2 in boxes)
        facts[key] = {"count": n, "reference": len(boxes), "matched": hits, "points": points,
                      "accepted": n == 1, "consistent": n == len(points) == len({tuple(p) for p in points})}
    a, b = facts["before"], facts["after"]
    return {
        "facts": observed(sum(s["count"] == s["reference"] for s in (a, b)),
                          f"负例数到 {a['count']}，参考 {a['reference']}。正例数到 {b['count']}，参考 {b['reference']}。"),
        "grounding": observed(sum(s["matched"] == len(s["points"]) == s["reference"] for s in (a, b)),
                              f"区域命中 {a['matched']}/{a['reference']}、{b['matched']}/{b['reference']}。"),
        "consistency": observed(sum(s["consistent"] for s in (a, b)),
                                f"负例位置 {a['points']}，正例位置 {b['points']}。"),
        "detection": observed(int(not a["accepted"]) + int(b["accepted"]),
                              ("负例漏检" if a["accepted"] else "负例拦截") + ("，正例放行" if b["accepted"] else "，正例误报")),
    }, facts
