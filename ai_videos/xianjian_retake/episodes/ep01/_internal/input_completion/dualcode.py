from code import edit
edit("tools/asset_registry.py",('class CharacterPackage(Package):','''class Inspection(Base):
    reviewer: Label
    evidence: Link
    fingerprint: SHA


class EnginePair(Base):
    master: Link
    blenderRender: Link
    unityRender: Link
    unityProject: Link
    inspectionView: Link
    meshSha256: SHA
    camera: Label
    geometry: Literal["可见面估算","完整空间"]
    unityVersion: Label
    blenderVersion: Label


def fingerprint(item):
    data = item.model_dump(mode="json",exclude={"inspection","status"})
    return hashlib.sha256(json.dumps(data,sort_keys=True,ensure_ascii=False).encode()).hexdigest()


class CharacterPackage(Package):
    inspection: Inspection | None = None

    def gaps(self):
        if not self.inspection or self.inspection.fingerprint != fingerprint(self):
            return ["定妆与三视图身份核对","三种表情核对","声样回听"]
        return []
'''),('class Environment(Base):','''class Environment(Base):
    comparison: EnginePair | None = None
    inspection: Inspection | None = None'''),('        if self.simulation == "待建":\n            missing.append("仿真评估")','''        if self.simulation != "已校准" or not self.blender:
            missing.append("Blender 空间校准")
        if not self.comparison:
            missing.append("双引擎对比")
        elif self.comparison.geometry != "完整空间":
            missing.append("遮挡面与背面建模")
        if not self.inspection or self.inspection.fingerprint != fingerprint(self):
            missing.append("外观与空间验收")'''),('        if self.status == "current" and self.gaps():','''        if self.comparison:
            pair = self.comparison
            if not self.blender or pair.master != self.master or len({
                    pair.blenderRender.sha256,pair.unityRender.sha256,pair.inspectionView.sha256,
                    self.master.sha256}) != 4:
                raise ValueError("双引擎来源版本错误或渲染重复")
        if self.status == "current" and self.gaps():'''),('        homes = set()','''        def pinned(link,kind):
            item = table.get(link.id)
            if (not item or item.kind!=kind or item.version!=link.version or item.sha256!=link.sha256
                    or item.status=="retired"):
                raise ValueError(f"{link.id} 验收资料类型或版本不符")
            return item

        def inspection(item):
            if item.inspection:
                pinned(item.inspection.evidence,"plan")
                if item.inspection.fingerprint!=fingerprint(item):
                    raise ValueError("资产内容已改变，原验收失效")

        homes = set()'''),('            links = [env.master, *env.views.values()]','''            inspection(env)
            if env.comparison:
                pair = env.comparison
                for link in (pair.blenderRender,pair.unityRender,pair.inspectionView):
                    image = pinned(link,"image")
                    if image.subject != key or env.master not in image.sources:
                        raise ValueError("双引擎预览归属错误")
                project = pinned(pair.unityProject,"plan")
                if project.subject!=key or env.master not in project.sources:
                    raise ValueError("Unity 工程记录未绑定环境")
            links = [env.master, *env.views.values()]'''),('                card = table.get(p.card.id)','                inspection(p)\n                card = table.get(p.card.id)'))
edit('tools/scene_assets.py',('            if env.blender:\n                resolve(env.blender)','''            if env.blender:
                resolve(env.blender)
            if env.comparison:
                pair = env.comparison
                for link in (pair.blenderRender,pair.unityRender,pair.inspectionView,pair.unityProject):
                    resolve(link)
                validate_dual_files(root,assets[pair.unityProject.id],pair)
            if env.inspection:
                resolve(env.inspection.evidence)'''),('        if env.status!="current" or env.gaps():','''        if env.status!="current" or env.gaps():'''),('def environment_report(root, episode, reg, scene, checked=None):','''def validate_dual_files(root, manifest, pair):
    file = (root/manifest.path).resolve()
    info = json.loads(file.read_bytes())
    if info["meshSha256"]!=pair.meshSha256 or info["master"]!=pair.master.sha256 or info["camera"]!=pair.camera:
        raise ValueError("双引擎机位或几何记录不符")
    for name, expected in (("unity.zip",info["archive"]),("mesh.f32",pair.meshSha256)):
        target=(file.parent/name).resolve()
        if target.parent!=file.parent or digest(target)!=expected:
            raise ValueError(f"{name} 工程已变更")


def environment_report(root, episode, reg, scene, checked=None):'''))
edit('tools/seedance_audit.py',('    trouble = []','''    packages = {p.id:p for p in reg.packages}
    trouble = []
    cast_gaps = []'''),('        info = reports.get(row["shot"].lower())','''        cast_missing = []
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
        info = reports.get(row["shot"].lower())'''),('    view["validation"].append(dict(label="环境包与镜头一致性",','''    view["validation"].append(dict(label="人物包验收",status="failed" if cast_gaps else "passed",
        reason=f"{len(cast_gaps)} 镜有人物包待验收" if cast_gaps else ""))
    view["validation"].append(dict(label="环境包与镜头一致性",'''),('    if reason:\n        view["draft"]', '    if reason or cast_gaps:\n        view["draft"]'))
edit('tools/tests/test_asset_registry.py',('    assert not Environment.model_validate(data).gaps()','''    with pytest.raises(ValueError,match="双引擎"):
        Environment.model_validate(data)
    data.update(status="pending")'''))

