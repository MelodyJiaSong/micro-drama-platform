"""按主版镜序审核 Seedance 正式输入。缺少绑定时仍逐镜报告失败。"""
import argparse
import json
import subprocess
from collections import Counter
from pathlib import Path

from tools import scene_assets, seedance_schema as schema
from tools.asset_registry import digest, registry

LABELS = ("生成参数", *schema.CHECKS, "角色包与资产指针", "镜序与原件一致性")
ERRORS = (ValueError, TypeError, KeyError, IndexError, AttributeError, OSError, subprocess.SubprocessError)


def checks(reasons):
    return [dict(label=label,status="failed" if reason else "passed",reason=reason)
            for label,reason in zip(LABELS,reasons,strict=True)]


def failed(reason):
    return checks([reason]*len(LABELS))


def audit_scene(root, episode, key, doc=None, reg=None, checked=None):
    doc = doc or scene_assets.load(episode)
    reg = reg or registry(episode.parent.parent)
    view = _inputs(root,episode,key,doc,reg,checked)
    from tools.scene_assets import environment_report
    try:
        reports = environment_report(root,episode,reg,doc.scenes[key],checked)
    except ERRORS as exc:
        reports = {}
        failure = str(exc).splitlines()[0]
    else:
        failure = "未绑定本镜环境包"
    packages = {p.id:p for p in reg.packages}
    trouble = []
    cast_gaps = []
    spatial=("场次实例与 Blender","本镜写实背景与来源","俯视与带景几何标识","动作分级与 Unity 预演")
    if any(e._field_review is not None for e in reg.environments.values()):
        spatial=(*spatial, scene_assets.FIELD_CHECK)
    counts=Counter()
    for row in view.get("shots", []):
        cast_missing = []
        for pid in (row.get("packages") or {}).values():
            package = packages.get(pid)
            if not hasattr(package,"gaps") or package.gaps():
                cast_missing.append(pid)
            elif package.inspection:
                from tools.asset_registry import verify_file
                asset = next(a for a in reg.assets if a.id==package.inspection.evidence.id)
                try:
                    verify_file(root,asset)
                except ERRORS:
                    cast_missing.append(pid)
        if cast_missing:
            cast_gaps.append(row["shot"])
        row["validation"].append(dict(label="人物包验收",status="failed" if cast_missing else "passed",
            reason="待核对定妆、视图、表情和声样 · "+"、".join(cast_missing) if cast_missing else ""))
        info = reports.get(row["shot"].lower())
        if info:
            row["environment"] = info
        for label in spatial:
            detail=info.get("checks",{}).get(label,"") if info else failure
            counts[label]+=bool(detail)
            row["validation"].append(dict(label=label,status="failed" if detail else "passed",reason=detail))
        reason = info["reason"] if info else failure
        if reason:
            trouble.append(row["shot"])
        row["validation"].append(dict(label="环境包与镜头一致性",
            status="failed" if reason else "passed",reason=reason))
    reason = f"{len(trouble)} 镜待核验，详见各镜环境主页" if trouble else ""
    if not view.get("shots"):
        reason = failure
    view["validation"].append(dict(label="人物包验收",status="failed" if cast_gaps else "passed",
        reason=f"{len(cast_gaps)} 镜有人物包待验收" if cast_gaps else ""))
    view["validation"].append(dict(label="环境包与镜头一致性",
        status="failed" if reason else "passed",reason=reason))
    for label in spatial:
        n=counts[label]
        view["validation"].append(dict(label=label,status="failed" if n or not view.get("shots") else "passed",
             reason=f"{n} 镜未通过" if n else "" if view.get("shots") else failure))
    if reason or cast_gaps:
        view["draft"] = True
    return view


def _inputs(root, episode, key, doc=None, reg=None, checked=None):
    """Return one review surface for both missing and compiled inputs."""
    doc = doc or scene_assets.load(episode)
    scene = doc.scenes[key]
    binding = episode / "_internal/scene_reviews" / key / "shot_inputs.json"
    try:
        view = scene_assets.review_plan(root,episode,key,doc=doc,reg=reg,checked=checked)
    except ERRORS as err:
        reason = str(err).splitlines()[0] or "资产版本异常"
        return dict(title=scene.title,error=reason,validation=failed(reason))
    rows = view["shots"]
    if not binding.is_file():
        for row in rows:
            row["candidates"] = row.pop("inputs")
            row.update(inputs=[],prompt=None,seconds=None)
            row["validation"] = checks([
                "未绑定模型、画幅、分辨率和时长",
                "缺结构化 Prompt 及原文",
                "缺正式上传清单与标签映射",
                "、".join(row["missing"]) or "选包未与正式上传原件核对",
                "缺本版正式输入绑定与文件摘要",
            ])
        view["validation"] = checks(["本场未绑定正式输入"]*len(LABELS))
        return view

    reasons = [""]*len(LABELS)
    try:
        link = json.loads(binding.read_bytes())
        source = (root/link["source"]).resolve()
        if (not source.is_relative_to((episode/"previews").resolve()) or source.name not in ("preview.json","audio_preview.json")
                or digest(source) != link["sha256"]):
            raise ValueError("正式输入已变更或超出本集目录")
        data = json.loads(source.read_bytes())
        plan = data["seedance"]
        result = schema.validation_report(plan)
        for i,check in enumerate(result,1):
            if check["status"] != "passed":
                reasons[i] = check.get("reason") or "结构未通过"
        try:
            bound = schema.require_compiled(plan)
            if link.get("requireStoryboard") or "storyboardSchema" in data:
                schema.require_storyboard(data)
        except schema.ValidationFailure:
            raise
        except ValueError as err:
            if hasattr(err,"errors"):
                for issue in err.errors()[:12]:
                    loc = issue["loc"]
                    col = (1 if "promptSpec" in loc or "promptPath" in loc or "promptSha256" in loc
                           else 2 if "inputs" in loc else 3 if "characterPackages" in loc else 0)
                    reasons[col] = reasons[col] or "缺失或无效字段 " + ".".join(map(str,loc))
            else:
                reasons[0] = str(err)
            raise
        expected = [s.id for s in scene.shots]
        sid = key.removeprefix(scene.part+"_")
        items = data["items"]
        actual = [i["shot"] for i in items if i["chapter"] == sid]
        if (
                len(items) != len(expected)
                or [g["id"] for g in plan["groups"]] != [key+"_"+st for st in expected]
                or any(len(g["shots"]) != 1 or g["shots"][0]["part"] != scene.part
                       or g["shots"][0]["item"] != i for i,g in enumerate(plan["groups"],1))):
            raise ValueError("输入须按分集、本场镜序逐镜绑定")
        if actual != expected:
            raise ValueError("输入未按主版完整覆盖本场镜头")
        from tools import preview_handoff
        from tools.visual_usage import VisualUsage
        from tools.asset_registry import check_pointers
        try:
            check_pointers(root,episode.parent.parent,plan["groups"],episode=episode)
        except ERRORS as err:
            reasons[3] = str(err).splitlines()[0]
            raise
        try:
            VisualUsage(root,source,data).check()
        except ERRORS as err:
            reasons[2] = str(err).splitlines()[0]
            raise
        preview_handoff.check(data,root,spatial=True,require_schema=True)
        by_shot = {}
        for g in plan["groups"]:
            prompt = "\n".join([g["prefix"],*(s["text"] for s in g["shots"]),g["suffix"]])
            path = (root/g["promptPath"]).resolve()
            if not path.is_relative_to(source.parent) or path.read_bytes() != prompt.encode():
                raise ValueError("Prompt 文件归属或原文不符")
            for shot in g["shots"]:
                item = items[shot["item"]-1]
                if item["chapter"] != sid:
                    continue
                if shot["staging"]["key"].removeprefix("ep"+str(int(episode.name[2:]))+"_") != sid+"_"+item["shot"]:
                    raise ValueError("分镜编号与输入不一致")
                by_shot[item["shot"].upper()] = dict(group=g["id"],prompt=prompt,inputs=g["inputs"],
                    seconds=g["seconds"],shared=len(g["shots"]),packages=shot["characterPackages"])
        for row in rows:
            row.update(by_shot[row["shot"]],validation=checks(reasons))
            row.pop("missing")
        view.update(draft=False,version=link["sha256"],title=data["title"],model=bound.model,
                    format=bound.format,validation=checks(reasons))
        return view
    except ERRORS as err:
        reason = str(err).splitlines()[0][:200] or "正式输入异常"
        reasons[4] = reason
        for i in (0,1,2,3):
            reasons[i] = reasons[i] or "正式输入未通过完整核验"
        for row in rows:
            row.update(inputs=[],prompt=None,seconds=None,validation=checks(reasons))
        view.update(draft=True,validation=checks(reasons))
        return view


def audit_binding(root,episode,path):
    """Validate just the registered scene named by this input, then verify its exact bytes."""
    try:
        doc = scene_assets.load(episode)
        scene_assets.check_coverage(episode, doc)
        data = json.loads(path.read_bytes())
        chapters = {item["chapter"] for item in data["items"]}
        parts = {shot["part"] for group in data["seedance"]["groups"] for shot in group["shots"]}
        if len(chapters) != 1 or len(parts) != 1:
            return failed("一份正式输入须完整对应同一分集的一场")
        key = f"{parts.pop()}_{chapters.pop()}"
        if key not in doc.scenes:
            return failed(f"{key} 未登记在逐场选包表")
        binding = episode / "_internal/scene_reviews" / key / "shot_inputs.json"
        if not binding.is_file() or (root / json.loads(binding.read_bytes())["source"]).resolve() != path.resolve():
            return failed(f"{key} 未绑定当前批次的正式输入")
        return audit_scene(root, episode, key, doc)["validation"]
    except ERRORS as err:
        return failed(str(err).splitlines()[0] or "输入文件无效")


def audit_episode(episode):
    root = episode.parents[3]
    doc = scene_assets.load(episode)
    scene_assets.check_coverage(episode,doc)
    reg = registry(episode.parent.parent)
    checked, scenes, totals = set(), {}, Counter()
    for key, scene in doc.scenes.items():
        view = audit_scene(root,episode,key,doc,reg,checked)
        ok = all(c["status"]=="passed" for c in view["validation"])
        rows = {r["shot"]:r for r in view.get("shots",[])}
        shots = {s.id:rows.get(s.id.upper(),{}).get("validation",view["validation"]) for s in scene.shots}
        scenes[key] = dict(part=scene.part,title=scene.title,passed=ok,checks=view["validation"],shots=shots)
        totals["scenes"] += 1
        totals["shots"] += len(shots)
        totals["passedScenes"] += int(ok)
        totals["passedShots"] += sum(all(c["status"]=="passed" for c in row) for row in shots.values())
    return dict(schema="seedance-compiled/v1",totals=dict(totals),scenes=scenes)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("episode",type=Path)
    cli.add_argument("--report",type=Path)
    args = cli.parse_args()
    report = audit_episode(args.episode.resolve())
    if args.report:
        args.report.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n","utf8")
    print(report["totals"])
    raise SystemExit(int(report["totals"]["passedScenes"] != report["totals"]["scenes"]))

