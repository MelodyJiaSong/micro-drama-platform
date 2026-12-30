from code import *
p='tools/asset_registry.py'
edit(p,('from pydantic import BaseModel','from pydantic import PrivateAttr, BaseModel'),('class Registry(Base):', '''SPACES = "_internal/environment_spaces.json"
Metric = Annotated[float,Field(allow_inf_nan=False)]
Point = Annotated[list[Metric],Field(min_length=3,max_length=3)]


class Placement(Base):
    """父级局部米制坐标。绕 Z 轴旋转，东 X 北 Y 上 Z。"""
    origin: Point
    yaw: Metric
    size: Point

    @model_validator(mode="after")
    def dimensions(self):
        if min(self.size)<=0:
            raise ValueError("空间尺寸须为正数")
        return self


class DetailLevels(Base):
    LOD0: Link | None
    LOD1: Link | None
    LOD2: Link | None
    LOD3: Link | None


class SpatialState(Base):
    project: Link
    inherits: ID | None
    lod: DetailLevels
    evidence: Link | None


class SpaceNode(Base):
    parent: ID | None
    title: Label
    kind: Literal["世界","地域","城镇","街区","街道","庭院","建筑","楼层","房间","室外","通道","场地","洞穴"]
    site: ID | None
    area: ID | None
    placement: Placement | None
    collection: Label | None = None
    states: dict[ID,SpatialState] = Field(default_factory=dict)


class Passage(Base):
    start: ID
    end: ID
    kind: Literal["门","楼梯","路","通道","窗"]
    startPoint: Point | None
    endPoint: Point | None
    width: Annotated[Metric,Field(gt=0)] | None
    height: Annotated[Metric,Field(gt=0)] | None
    evidence: Link | None


class SpatialCatalog(Base):
    schemaVersion: Literal["environment-spaces/v1"]
    drama: ID
    units: Literal["m"]
    nodes: dict[ID, SpaceNode] = Field(min_length=1)
    passages: list[Passage]

    @model_validator(mode="after")
    def hierarchy(self):
        if sum(n.parent is None for n in self.nodes.values())!=1:
            raise ValueError("空间树必须有唯一根节点")
        names=set()
        for key,n in self.nodes.items():
            if (n.parent,n.title) in names:
                raise ValueError(f"{key} 同级空间重名")
            names.add((n.parent,n.title))
            seen=set()
            while key is not None:
                if key not in self.nodes or key in seen:
                    raise ValueError(f"{key} 空间父级缺失或成环")
                seen.add(key)
                key=self.nodes[key].parent
            if n.area and not n.site:
                raise ValueError("区域缺少工程归属")
        return self

    def validate_assets(self, reg):
        import math
        assets={a.id:a for a in reg.assets}
        def pin(link,kind):
            item=assets.get(link.id)
            if not item or item.status=="retired" or item.kind!=kind or (item.sha256,item.version)!=(link.sha256,link.version):
                raise ValueError(f"{link.id} 空间引用失效")
            return item
        sites={b.site for b in reg.buildings.values()}
        areas={(reg.buildings[e.instance].site,e.area):e.areaTitle for e in reg.environments.values()}
        found={}
        frames={}
        for key,n in self.nodes.items():
            if n.site is not None and n.site not in sites:
                raise ValueError(f"{key} 未知工程")
            if n.site and key!=n.site and (not n.parent or self.nodes[n.parent].site!=n.site):
                raise ValueError(f"{key} 不在所属工程下")
            if n.area:
                pair=(n.site,n.area)
                if pair in found or areas.get(pair)!=n.title:
                    raise ValueError(f"{key} 重复区域或名称不一致")
                found[pair]=key
            expected={k for k,b in reg.buildings.items() if b.site==key}
            if set(n.states)!=expected or (key in sites and key!=n.site):
                raise ValueError(f"{key} 空间实例不完整")
            for k,s in n.states.items():
                if s.project!=reg.buildings[k].blender or s.inherits!=(None if k==key else key):
                    raise ValueError(f"{k} 实例工程或基准继承不一致")
                refs=[f for _,f in s.lod if f]
                if len({f.sha256 for f in refs})!=len(refs):
                    raise ValueError("不同 LOD 不能重复使用同一模型")
                for ref in refs:
                    model=pin(ref,"geometry")
                    if model.subject!=k or (ref!=s.project and s.project not in model.sources):
                        raise ValueError(f"{k} LOD 来源错误")
                if s.evidence and (not refs or any(f not in pin(s.evidence,"plan").sources for f in [s.project,*refs])):
                    raise ValueError("LOD 验收凭证未绑定模型")
        if set(found)!=set(areas) or not sites.issubset(self.nodes):
            raise ValueError("存在未挂接的环境或区域")
        def transform(point,frame):
            x,y,z=point
            a=math.radians(frame.yaw)
            c,s=math.cos(a),math.sin(a)
            return [x*c-y*s+frame.origin[0],x*s+y*c+frame.origin[1],z+frame.origin[2]]
        def world(key,point):
            while self.nodes[key].parent:
                frame=self.nodes[key].placement
                if not frame:
                    raise ValueError(f"{key} 未定位")
                point=transform(point,frame)
                key=self.nodes[key].parent
            return point
        def inside(p,size):
            return all(abs(v)<=d/2+.002 for v,d in zip(p,size))
        for key,node in self.nodes.items():
            f=node.placement
            parent=self.nodes[node.parent].placement if node.parent else None
            if f and parent:
                from itertools import product
                for corner in product(*[(-d/2,d/2) for d in f.size]):
                    if not inside(transform(corner,f),parent.size):
                        raise ValueError(f"{key} 空间越界")
        for p in self.passages:
            if p.start==p.end or p.start not in self.nodes or p.end not in self.nodes:
                raise ValueError("连接端点错误")
            if p.evidence:
                pin(p.evidence,"plan")
                if None in (p.width,p.height,p.startPoint,p.endPoint):
                    raise ValueError("连接测量不完整")
                for key,point in [(p.start,p.startPoint),(p.end,p.endPoint)]:
                    frame=self.nodes[key].placement
                    if not frame or not inside(point,frame.size):
                        raise ValueError("连接端点越界")
                if math.dist(world(p.start,p.startPoint),world(p.end,p.endPoint))>.002:
                    raise ValueError("门窗或通道两端不吻合")
        return found


class Registry(Base):
    _spatial: SpatialCatalog | None = PrivateAttr(default=None)
    _space_ids: dict = PrivateAttr(default_factory=dict)'''),('    for asset in reg.assets:\n        if asset.photo:', '''    if reg.buildings:
        path=owner/SPACES
        if not path.is_file():
            raise ValueError("缺少环境空间树")
        spatial=SpatialCatalog.model_validate_json(path.read_bytes())
        if spatial.drama!=reg.drama:
            raise ValueError("空间树归属不符")
        reg._space_ids=spatial.validate_assets(reg)
        reg._spatial=spatial
    for asset in reg.assets:
        if asset.photo:'''),('        out = Path(__file__).parent / "schemas/drama-assets.schema.json"','''        out = Path(__file__).parent / "schemas/drama-assets.schema.json"
        out.with_name("environment-spaces.schema.json").write_text(json.dumps({
            "$schema":"https://json-schema.org/draft/2020-12/schema",**SpatialCatalog.model_json_schema()
        },ensure_ascii=False,indent=2)+"\\\\n","utf8")'''))

