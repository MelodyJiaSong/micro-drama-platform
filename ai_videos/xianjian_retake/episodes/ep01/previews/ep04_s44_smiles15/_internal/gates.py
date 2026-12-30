from pathlib import Path
p=Path('tools/seedance_schema.py')
s=p.read_text('utf-8-sig')
i=s.index('def validate_pair');j=s.index('    names, speakers',i);k=s.index('    require(bool(refs)',j)
a=s[i:j]
s=s[:i]+'def validate_timing(spec: Prompt):\n'+s[j:k]+"""    return names, speakers


"""+a+"""    names, speakers = validate_timing(spec)
"""+s[k:]
i=s.index('def validate_plan(');j=s.index('SCHEMAS = ',i)
s=s[:i]+'''CHECKS = ("Prompt Schema", "上传参考 Schema")


class ValidationFailure(ValueError):
    def __init__(self, checks):
        self.checks = checks
        super().__init__("；".join(f"{c['label']}：{c['reason']}" for c in checks if c.get("reason")))


def validation_report(plan):
    """Recompute both columns from the supplied plan. Never trust saved status flags."""
    results = [dict(label=label, status="passed") for label in CHECKS]

    def fail(index, reason):
        if results[index]["status"] != "failed":
            results[index].update(status="failed", reason=reason)

    groups = plan.get("groups")
    if plan.get("schemaVersion") != VERSION or not isinstance(groups, list) or not groups:
        for i in range(2):
            fail(i, "需提供 seedance-inputs/v1 结构化输入和生成组")
        return results

    ids, bindings = set(), {}
    for group in groups:
        if not isinstance(group, dict):
            for i in range(2):
                fail(i, "无效生成组")
            continue
        gid = group.get("id", "?")
        spec = None
        try:
            spec = Prompt.model_validate(group.get("promptSpec"))
            validate_timing(spec)
            require(spec.id not in ids, "Prompt 编号重复")
            ids.add(spec.id)
            require(type(group["seconds"]) is int and spec.seconds == group["seconds"]
                    and re.findall(r"\\b\\d+:\\d+\\b", plan["format"]) == [spec.ratio],
                    "时长或画幅不符")
            require(len(spec.shots) == len(group["shots"]), "分镜数不符")
            for draft, shot in zip(spec.shots, group["shots"]):
                stage = shot["staging"]
                require(draft.key == stage["key"] and draft.positions == stage["positions"], "镜号或走位不符")
        except (ValueError, KeyError, TypeError) as exc:
            fail(0, f"{gid}：{str(exc).splitlines()[0]}")
        try:
            uploads = Uploads.model_validate({"inputs": group["inputs"]})
            if spec is None:
                if results[1]["status"] == "passed":
                    results[1].update(status="pending", reason="待 Prompt 修复后核对人物与参考")
                continue
            validate_pair(spec, uploads)
            for ref in uploads.inputs:
                binding = (ref.kind, ref.slot, ref.character, ref.sha256)
                require(bindings.setdefault(ref.asset, binding) == binding,
                        f"{ref.asset} 跨组指向了不同的原件、角色或用途")
            if spec.mode == "scene":
                mapping = {"plate": "plate", "overhead": "camera", "blocking": "figures"}
                views = {mapping[r.slot]: r.sha256 for r in uploads.inputs if r.slot in mapping}
                for shot in group["shots"]:
                    require(shot.get("inputViews") == views, "空间图与镜头不符")
        except (ValueError, KeyError, TypeError, AttributeError) as exc:
            fail(1, f"{gid}：{str(exc).splitlines()[0]}")
            if results[0]["status"] == "passed":
                results[0].update(status="pending", reason="待上传参考修复后核对原文")
            continue
        try:
            prefix, bodies, suffix = render(spec, uploads)
            require((prefix, bodies, suffix) == (group["prefix"], [s["text"] for s in group["shots"]],
                                                group["suffix"]), "提示词与结构化原稿不一致")
        except (ValueError, KeyError, TypeError) as exc:
            fail(0, f"{gid}：{exc}")
    return results


def validate_plan(plan, *, required=False):
    if not required and "schemaVersion" not in plan and not any("promptSpec" in g for g in plan["groups"]):
        return [dict(label=label, status="pending", reason="旧版仅回看") for label in CHECKS]
    checks = validation_report(plan)
    if any(check["status"] != "passed" for check in checks):
        raise ValidationFailure(checks)
    return checks


'''+s[j:]
s=s.replace("from pydantic import BaseModel, ConfigDict, Field, StringConstraints, ValidationError","from pydantic import BaseModel, ConfigDict, Field, StringConstraints")
s=s.replace('        print("Seedance 输入结构与 Prompt 一致。文件完整性另跑 preview_handoff。")','        print("Validation · 必验\\n" + "\\n".join(f"{name}：通过" for name in CHECKS))')
p.write_text(s,'utf8')

