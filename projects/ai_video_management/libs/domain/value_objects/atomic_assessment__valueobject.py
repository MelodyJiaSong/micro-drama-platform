"""Stage two consumes typed observations. Only the numeric gate determines pass/fail."""
from .atomic_measurement__valueobject import items, measure
from .eval_policy__valueobject import digest
from .image_inventory__valueobject import inventory_observations, SIDES
from .observation_grade__valueobject import assess, observed, pair_observations


def predicates(expression):
    return [(term.split(":", 1)[0], term.split(":", 1)[-1].split("|")) for term in expression.split()]


def validate_profile(row, profile, mapping):
    fields = items(profile)
    method = profile["method"]
    expected = {"structure": "json", "pair": "attempts", "count": "inventory"}.get(row["policy"]["mode"], "extract")
    if method != expected:
        raise ValueError("测量方式与输入不匹配")
    if method != "extract":
        expected_keys = {"json": {"type", "shots", "duration"},
                         "attempts": {s + str(i) for s in SIDES for i in range(2)},
                         "inventory": {s + "_" + x for s in SIDES
                                       for x in ("image_kind", "real_people", "mannequins", "evidence")}}
        if mapping or set(fields) != expected_keys[method]:
            raise ValueError("程序测量字段不匹配")
        return
    if set(mapping) != {d["id"] for d in row["policy"]["dimensions"]}:
        raise ValueError("计分维度未绑定测量项")
    used = set()
    for condition in mapping.values():
        if set(condition) - {"alternative", "zero"} != {"full", "partial"}:
            raise ValueError("分档条件不全")
        for expression in condition.values():
            if not expression.strip():
                raise ValueError("分档条件为空")
            for key, choices in predicates(expression):
                used.add(key)
                if key not in fields or any(c not in [*fields[key][1]["values"], "*"] for c in choices):
                    raise ValueError("分档条件引用未定义的观察值")
    if set(fields) != used:
        raise ValueError("测量项没有评分用途 " + ", ".join(sorted(set(fields) - used)))


def levels(values, mapping):
    result = {}
    for dimension, rule in mapping.items():
        full, partial = predicates(rule["full"]), predicates(rule["partial"])
        alt = predicates(rule.get("alternative", ""))
        zero = predicates(rule.get("zero", ""))
        keys = list(dict.fromkeys(k for k, _ in full + partial + alt + zero))
        detail = "，".join(f"{k}={values[k]['value'] if values[k]['coverage']=='present' else values[k]['coverage']}"
                           for k in keys)
        def matches(k, options):
            v = values[k]
            return v["coverage"] == "present" and ("*" in options or v["value"] in options)
        statuses = {values[k]["verification_status"] for k in keys}
        if "contradicted" in statuses:
            level = 0
        elif statuses & {"insufficient_evidence", "not_verifiable", "partially_supported"} or any(
                values[k]["coverage"] == "unknown" for k in keys):
            level = None
        elif zero and all(matches(k, opts) for k, opts in zero):
            level = 0
        elif all(matches(k, opts) for k, opts in full) or (alt and all(matches(k, opts) for k, opts in alt)):
            level = 2
        else:
            level = int(any(matches(k, opts) for k, opts in partial))
        result[dimension] = observed(level, detail)
    return result


def assess_record(record, policy, mapping, reference=None):
    """Do not inspect source text, images or extractor prompts here."""
    obs = {o["predicate"]: o for group in record["observations"].values() for o in group}
    values = {k: o["value"] for k, o in obs.items()}
    mode = policy["mode"]
    if mode == "pair":
        evidence = pair_observations([{s: values[s + str(i)] for s in SIDES} for i in range(2)])
    elif mode == "structure":
        kind, shots = values["type"], values["shots"]
        if kind is None:
            evidence = {d["id"]: observed(None, "输入存在歧义") for d in policy["dimensions"]}
        else:
            evidence = {"shape": observed(2 if kind == "dict" else int(kind != "invalid_json"), kind),
                        "shots": observed(2 if shots == "list" else int(shots != "absent"), shots),
                        "fields": observed(int(shots != "absent") + int(values["duration"]), str(values))}
    elif mode == "count":
        data = {s: [dict(image_kind=values[s+"_image_kind"] or "unknown", real_people=values[s+"_real_people"],
                         mannequins=values[s+"_mannequins"], evidence=values[s+"_evidence"], colors=[])] for s in SIDES}
        evidence, _ = inventory_observations("plate_people", data, reference)
    else:
        evidence = levels(obs, mapping)
    result = assess(policy, evidence)
    result["policy_digest"] = digest([policy, mapping, reference])
    return result


def validate_examples(row, profile, mapping, examples, reference=None):
    """Examples are display-only. Verify both complete sets with the same decision engine."""
    fields = items(profile)
    if set(examples) != set(fields) or any(type(v) is not list or len(v) != 2 for v in examples.values()):
        raise ValueError("每项必须恰有一对测量示例")
    for i, expected in enumerate(("fail", "pass")):
        values = []
        for key, (_, field) in fields.items():
            value = examples[key][i]
            if profile["method"] == "extract" and value != [] and value not in field["values"]:
                raise ValueError("示例取值未定义 " + key)
            if profile["method"] == "json":
                if (key == "duration" and type(value) is not bool) or (key != "duration" and value not in
                        ("dict", "list", "str", "bool", "Decimal", "NoneType", "invalid_json", "absent")):
                    raise ValueError("结构示例类型无效")
            values.append(dict(predicate=key, value=value, coverage="absent" if value == [] else "present",
                               verification_status="not_verified"))
        result = assess_record({"observations": {"example": values}}, row["policy"], mapping, reference)
        if result["status"] != expected:
            raise ValueError(f"{row['id']} 的 {expected} 示例与评分结果不符")


def replay(row, record, profile, mapping, reference=None):
    validate_profile(row, profile, mapping)
    context = record["context"]
    original = {"categories": context["requirements"], "task": context["task"], "method": context["method"]}
    if digest(record) != digest(measure(row["id"], original, context["input"])):
        raise ValueError("测量记录与原始证据不一致")
    # A retired field may be ignored. Never reinterpret an existing observation.
    previous = items(original)
    if original["task"] != profile["task"] or original["method"] != profile["method"]:
        raise ValueError("测量任务不同")
    for key, (category, current) in items(profile).items():
        prior_category, prior = previous.get(key, (None, {}))
        if (category != prior_category or prior["question"] != current["question"]
                or not set(prior["values"]) <= set(current["values"])):
            raise ValueError("测量字段版本不兼容")
    return assess_record(record, row["policy"], mapping, reference)
