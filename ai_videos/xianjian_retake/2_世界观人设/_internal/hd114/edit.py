from pathlib import Path
p=Path("tools/asset_registry.py")
s=p.read_text('utf8')
def sub(a,b):
 global s
 assert a in s,a
 s=s.replace(a,b,1)
sub('class SpaceState(Base):','''VIEWS = ("正向","反向","侧向","广角空间总览","俯视布局")
ViewName = Literal["正向","反向","侧向","广角空间总览","俯视布局"]


class CodexPhoto(Base):
    """原生高清 Codex 横幅图，仅允许纯文本或同场已验证的正向原图作参考，禁止 Blender 截图、渲染及其衍生物。"""
    provider: Literal["codex_imagegen"]
    operation: Literal["image_gen"]
    requestId: Annotated[str, Field(pattern=r"^[0-9a-f]{32}$")]
    instance: ID
    view: ViewName
    width: Annotated[int, Field(ge=1280)]
    height: Annotated[int, Field(ge=720)]


class SpaceState(Base):''')
sub('views: dict[Literal["正向","反向","侧向","广角空间总览","俯视布局"],Link] = Field(min_length=5, max_length=5)','''views: dict[ViewName,Link | None] = Field(min_length=5, max_length=5,
        description="五张独立高清 Codex 原图，禁止 Blender 截图、渲染和衍生图。待补项填 null，缺一禁止验收。",
        json_schema_extra={"required":list(VIEWS)})''')
sub('missing = [v for v in ("正向","反向","侧向","广角空间总览","俯视布局") if v not in self.views]','missing = ["待补 Codex 高清图 · "+v for v in VIEWS if not self.views.get(v)]')
sub('if len(set(v.sha256 for v in self.views.values())) != len(self.views):','filled = [v.sha256 for v in self.views.values() if v]\n        if len(set(filled)) != len(filled):')
sub('''        if len({s.blender.sha256 for s in [self,*self.variants.values()]})!=1+len(self.variants):
            raise ValueError("不同空间状态不得复用同一工程")''','''            if state.blender != self.blender:
                raise ValueError("同一地点不同状态必须共用一个 Blender 工程")''')
sub('class Asset(Link):','class Asset(Link):\n    photo: CodexPhoto | None = None')
sub('An immutable physical state. Multiple states can belong to the same site.','一个完整地点一个 Blender 文件。大堂、楼层和客房共用工程，不同时态用同一文件中的独立 Scene。')
sub('    site: ID','    site: ID\n    scene: Label = "Scene"')
sub('claimed, paths, states = set(), set(), set()','claimed, paths, states = set(), {}, set()\n        levels, scene_names, photo_ids, photo_hashes = {}, set(), set(), set()')
sub('project.subject!=key','project.subject!=building.site')
sub(' or project.sha256 in paths','')
sub('paths.add(project.sha256)','''if (levels.setdefault(building.site,building.blender)!=building.blender
                    or paths.setdefault(project.sha256,building.site)!=building.site
                    or (building.site,building.scene) in scene_names):
                raise ValueError("一个地点只能绑定一个 Blender 文件，各状态必须对应不同 Scene")
            scene_names.add((building.site,building.scene))''')
s=s[:s.index('                    img=pinned(link,"image")')]+'''                    if link is None:
                        continue
                    img=pinned(link,"image")
                    proof=img.photo
                    if (img.category!="背景" or img.subject!=card or not proof or proof.instance!=v.instance
                        or proof.view!=name or proof.width<=proof.height or proof.requestId in photo_ids
                        or img.sha256 in photo_hashes or (img.sources and (name=="正向" or
                        img.sources!=[v.views["正向"]]))):
                        raise ValueError(f"{card} {name} 须独立高清 Codex 原图，禁止三维或不明来源衍生图")
                    photo_ids.add(proof.requestId)
                    photo_hashes.add(img.sha256)
'''+s[s.index('                if v.status=="current" and any'):]
p.write_text(s,'utf8')
p=Path('tools/scene_assets.py');s=p.read_text('utf8').replace('*env.views.values()))','*env.views.values()) if a)').replace('*env.views.values())}', '*env.views.values()) if a}').replace('for link in env.views.values():\n                resolve(link)','for link in env.views.values():\n                if link: resolve(link)')
p.write_text(s,'utf8')
