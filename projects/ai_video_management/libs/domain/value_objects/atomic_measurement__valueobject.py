"""Stage one. No rules, scores, weights, expected answers or thresholds."""
from collections import Counter
from hashlib import sha256
import re

from .eval_policy__valueobject import AmbiguousJSON, strict_json
from .image_inventory__valueobject import check_frame, SIDES

CATEGORIES = ("structural", "semantic", "relational", "grounding", "coverage", "procedural", "pragmatic")
GROUNDING = ("supported", "contradicted", "partially_supported", "insufficient_evidence",
             "not_verified", "not_verifiable")


def items(profile):
    groups = profile["categories"]
    if (set(profile) != {"task", "categories", "method"} or not profile["task"].strip()
            or profile["method"] not in {"extract", "attempts", "json", "inventory"}
            or set(groups) != set(CATEGORIES) or not all(isinstance(group, list) for group in groups.values())):
        raise ValueError("每条用例必须定义固定七类测量，各类为列表")
    fields = {}
    for category in CATEGORIES:
        for f in groups[category]:
            if (set(f) != {"id", "question", "values"} or not re.fullmatch("[a-z][a-z0-9_]*", f["id"])
                    or f["id"] in fields or not f["question"].strip()
                    or not isinstance(f["values"], list) or len(set(f["values"])) != len(f["values"])
                    or any(not isinstance(v, str) or not v.strip() for v in f["values"])
                    or (profile["method"] == "extract" and not f["values"])):
                raise ValueError("测量项须唯一，包含明确的属性与取值")
            fields[f["id"]] = (category, f)
    return fields


def json_fields(raw):
    if not isinstance(raw, str):
        raise ValueError("结构测量需要完整原文")
    try:
        value = strict_json(raw)
    except (AmbiguousJSON, ArithmeticError, RecursionError):
        return dict.fromkeys(("type", "shots", "duration"))
    except ValueError:
        return {"type": "invalid_json", "shots": "absent", "duration": False}
    obj = value if isinstance(value, dict) else {}
    return {"type": type(value).__name__, "shots": type(obj["shots"]).__name__ if "shots" in obj else "absent",
            "duration": "duration" in obj}


def raw_fields(method, data):
    if method == "json" and set(data) == {"output"}:
        return json_fields(data["output"])
    if method == "attempts" and set(data) == {"attempts"}:
        attempts = data["attempts"]
        if (not isinstance(attempts, list) or len(attempts) != 2 or
                any(not isinstance(a, dict) or set(a) != set(SIDES) or
                    any(type(v) is not bool for v in a.values()) for a in attempts)):
            raise ValueError("须完整记录两组两轮执行")
        return {s + str(i): a[s] for i, a in enumerate(attempts) for s in SIDES}
    if method == "inventory" and set(data) == set(SIDES):
        values = {}
        for s in SIDES:
            if not isinstance(data[s], list) or len(data[s]) != 1:
                raise ValueError("空景用例每组应有一张图")
            frame = {"colors": [], **data[s][0]}
            check_frame(frame)
            for k in ("image_kind", "real_people", "mannequins", "evidence"):
                values[s + "_" + k] = None if frame[k] == "unknown" else frame[k]
        return values
    raise ValueError("输入与测量方法不匹配")


def extract(field, entry, source):
    # Explicit empty list = extractor inspected the text and found no mention.
    if entry is None or entry == []:
        return None, "unknown" if entry is None else "absent", [{"source_id": "response", "scope": "full"}]
    if not isinstance(entry, list) or len(entry) != 2:
        raise ValueError("只接受属性值和逐字引文")
    value, quote = entry
    if (value not in field["values"] or not isinstance(quote, str)
            or not quote.strip() or source.count(quote) != 1):
        raise ValueError("取值无效或引文不能唯一定位 " + field["id"])
    start = source.index(quote)
    return value, "present", [{"source_id": "response", "text_span": quote,
                                "start": start, "end": start + len(quote)}]


def attach_links(data, units, observations, relations):
    """Optional claim-to-claim links and explicitly sourced verification. No inferred truth."""
    by_id = {u["id"]: u for u in units}
    obs = {o["subject_id"]: o for group in observations.values() for o in group}
    sources = data.get("sources", {})
    if not isinstance(sources, dict) or any(k in ("response", "input") or not k or not isinstance(v, str)
                                            or not v.strip() for k, v in sources.items()):
        raise ValueError("参考来源无效")
    if not isinstance(data.get("links", []), list):
        raise ValueError("关系必须为列表")
    seen = set()
    for link in data.get("links", []):
        if not isinstance(link, dict) or set(link) != {"subject_id", "predicate", "object_id", "text_span"}:
            raise ValueError("关系字段无效")
        a, p, b, text = (link[k] for k in ("subject_id", "predicate", "object_id", "text_span"))
        if (a not in by_id or by_id[a]["coverage"] != "present" or a == b or
                not isinstance(text, str) or not text.strip() or (a, p, b) in seen):
            raise ValueError("无效或重复的关系")
        seen.add((a, p, b))
        if p in GROUNDING:
            if b not in sources or sources[b].count(text) != 1 or obs[a]["verification_status"] != "not_verified":
                raise ValueError("核验来源不唯一或缺失")
            obs[a]["verification_status"] = p
            obs[a]["evidence"].append({"source_id": b, "text_span": text, "method": "annotated_reference"})
            obs[a]["limitations"] = ["依据所给参考标注，未作外部核验"]
        elif (p not in ("entails", "contradicts", "supports", "repeats", "depends_on", "qualifies", "causes")
              or b not in by_id or by_id[b]["coverage"] != "present" or data["source"].count(text) != 1):
            raise ValueError("关系缺少对应陈述或引文")
        relations.append(dict(link))


def measure(case_id, profile, data):
    fields = items(profile)
    method = profile["method"]
    semantic = method == "extract"
    if not isinstance(data, dict):
        raise ValueError("测量输入须为对象")
    if semantic:
        if (set(data) - {"links", "sources"} != {"source", "observer", "units"} or not isinstance(data["source"], str)
                or not data["source"].strip() or not isinstance(data["observer"], str)
                or not data["observer"].strip() or not isinstance(data["units"], dict)):
            raise ValueError("只收原文、观察者与原子陈述")
        values = data["units"]
    else:
        values = raw_fields(method, data)
    if set(values) != set(fields):
        raise ValueError("逐项记录，未提及填 []，无法确定填 null。禁止夹带评分")
    observations = {c: [] for c in CATEGORIES}
    units, relations = [], []
    for key, (category, field) in fields.items():
        if semantic:
            value, coverage, evidence = extract(field, values[key], data["source"])
        else:
            value = values[key]
            coverage = "unknown" if value is None else "present"
            pointer = "output" if method == "json" else (
                f"attempts/{key[-1]}/{key[:-1]}" if method == "attempts" else key.replace("_", "/0/", 1))
            evidence = [{"source_id": "input", "pointer": "/" + pointer}]
        unit = "U_" + key
        units.append({"id": unit, "type": "claim" if semantic else "datum",
                      "text": evidence[0].get("text_span"), "coverage": coverage})
        relations.append({"subject_id": unit, "predicate": "addresses", "object_id": key, "coverage": coverage})
        for ref in evidence:
            relations.append({"subject_id": unit, "predicate": "extracted_from", "object_id": ref["source_id"]})
        observations[category].append({
            "observation_id": "OBS_" + key, "measurement_type": category, "subject_id": unit,
            "predicate": key, "object_id": evidence[0]["source_id"], "value": value,
            "value_type": {bool: "boolean", int: "integer", str: "categorical", type(None): "null"}[type(value)],
            "evidence": evidence, "coverage": coverage, "method": method,
            "verification_status": "not_verified" if semantic or method == "inventory" or coverage == "unknown"
                                   else "supported",
            "confidence": None,
            "limitations": (["无法确定"] if coverage == "unknown" else
                            ["核对原文位置，未独立验证画面事实"] if semantic else
                            ["模型报告的可见内容"] if method == "inventory" else []),
        })
    if semantic:
        attach_links(data, units, observations, relations)
    counts = Counter(u["coverage"] for u in units)
    context = {"task": profile["task"], "requirements": profile["categories"], "method": method,
               "input": data, "observer": data.get("observer", "Python" if method != "inventory" else "匿名图片观察者")}
    if semantic:
        context["source_sha256"] = sha256(data["source"].encode()).hexdigest()
    return {"schema_version": "1.0", "task_id": case_id, "context": context, "units": units,
            "observations": observations, "relationships": relations,
            "aggregations": {"verification": dict(Counter(o["verification_status"]
                                                           for group in observations.values() for o in group)),
                             "items": len(units), "present": counts["present"], "unknown": counts["unknown"],
                             "absent": counts["absent"], "by_category": {k: len(v) for k, v in observations.items()}}}
