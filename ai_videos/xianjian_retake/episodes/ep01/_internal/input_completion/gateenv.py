from code import edit
from pathlib import Path
edit('tools/seedance_audit.py',('def audit_scene(root, episode, key, doc=None, reg=None, checked=None):','''def audit_scene(root, episode, key, doc=None, reg=None, checked=None):
    doc = doc or scene_assets.load(episode)
    reg = reg or registry(episode.parent.parent)
    view = _inputs(root,episode,key,doc,reg,checked)
    if not doc.assetStandard and reg.schemaVersion == "drama-assets/v1":
        return view
    from tools.scene_assets import environment_report
    try:
        reports = environment_report(root,episode,reg,doc.scenes[key],checked)
    except ERRORS as exc:
        reports = {}
        failure = str(exc).splitlines()[0]
    else:
        failure = "未绑定本镜环境包"
    trouble = []
    for row in view.get("shots", []):
        info = reports.get(row["shot"].lower())
        if info:
            row["environment"] = info
        reason = info["reason"] if info else failure
        if reason:
            trouble.append(row["shot"])
        row["validation"].append(dict(label="环境包与镜头一致性",
            status="failed" if reason else "passed",reason=reason))
    reason = f"{len(trouble)} 镜待核验，详见各镜环境主页" if trouble else ""
    if not view.get("shots"):
        reason = failure
    view["validation"].append(dict(label="环境包与镜头一致性",
        status="failed" if reason else "passed",reason=reason))
    if reason:
        view["draft"] = True
    return view


def _inputs(root, episode, key, doc=None, reg=None, checked=None):'''),('        return checks([next((r["reason"] for r in column if r["status"] != "passed"),"")\n                       for column in zip(*results,strict=True)])','''        return [next((r for r in column if r["status"] != "passed"),column[0])
                for column in zip(*results,strict=True)]'''))
p=Path('tools/scene_assets.py')
edit(p,('def audit(episode):','''def environment_report(root, episode, reg, scene, checked=None):
    """A historical camera view can be displayed without granting permission to render."""
    if reg.schemaVersion != "drama-assets/v2":
        raise ValueError("环境资产标准已回退")
    assets = {a.id:a for a in reg.assets}
    book = json.loads((episode.parent.parent/"2_世界观人设/_internal/continuity.json").read_bytes())
    homes = {(g["id"],c["id"]):c for g in book["groups"] if g.get("kind")=="background" for c in g["cards"]}
    checked = set() if checked is None else checked
    def resolve(link):
        a = assets[link.id]
        if (a.version,a.sha256) != (link.version,link.sha256) or a.status=="retired":
            raise ValueError(f"{link.id} 版本已失效")
        if a.id not in checked:
            verify_file(root,a)
            checked.add(a.id)
        return a

    result = {}
    for shot in scene.shots:
        use = shot.environment
        if not use or use.home not in reg.environments:
            continue
        env = reg.environments[use.home]
        issues = []
        try:
            master = resolve(env.master)
            plate = resolve(use.plate)
            home = homes.get((env.deck,env.card))
            if not home or home["images"][0]["path"] != master.path or use.master != env.master:
                issues.append("主页母图与选包版本不符")
            for link in env.views.values():
                resolve(link)
            if env.blender:
                resolve(env.blender)
            if plate.slot!="plate" or use.plate not in shot.references:
                issues.append("镜头背景与选包不符")
            if use.method=="直接":
                if use.plate != env.master:
                    issues.append("直接引用须使用母图原件")
            elif not use.source or use.source not in plate.sources:
                issues.append("未绑定衍生来源")
            else:
                source = resolve(use.source)
                if source.sha256 != master.sha256 and use.source not in env.views.values():
                    issues.append("来源与主页母图不同，待对照")
                if use.method=="换机位" and not use.review:
                    issues.append("缺少换机位外观复核")
                if use.method=="待核对":
                    issues.append("未核对机位")
        except (OSError,KeyError,ValueError,IndexError) as exc:
            issues.append(str(exc).splitlines()[0])
        if env.status!="current" or env.gaps():
            issues.append("环境包待审")
        result[shot.id] = dict(deck=env.deck,card=env.card,title=env.title,
            method=use.method,version=env.master.version,gaps=env.gaps(),reason="；".join(issues))
    return result


def audit(episode):'''))

