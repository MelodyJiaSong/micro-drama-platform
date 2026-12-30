from code import *
edit('tools/asset_registry.py',('    collections: dict[ID,Label] = Field(default_factory=dict)','''    collections: dict[ID,Label] = Field(default_factory=dict)
    modules: list[Link] = Field(default_factory=list)
    observed: Label | None = None
    design: Label | None = None
    built: Label | None = None
    reference: Label | None = None'''),('            if n.collections and set(n.collections)', '''            for link in n.modules:
                mod=pin(link,"geometry")
                if (not n.site or mod.subject!=key or not mod.path.endswith(".blend") or
                        any(link not in assets[b.blender.id].sources for b in reg.buildings.values() if b.site==n.site)):
                    raise ValueError(f"{key} 子工程未绑定所有所属实例")
            if n.collections and set(n.collections)'''),('        if not node.placement:\n            missing.append("空间定位待测")','''        if not node.placement:
            missing.append("空间定位待测")
        if not all(ref for _,ref in state.lod):
            missing.append("LOD 分级模型未齐")'''),('            if p.start==p.end','            if p.start==p.end'))
edit(ui/'lib/continuity.ts',('design?:string;observed?:string;reference?:string;', 'design?:string;observed?:string;reference?:string;built?:string;'))
edit(ui/'components/EnvironmentLibrary.tsx',('(n.observed||n.design)','(n.observed||n.design||n.built)'),('      {n.design&&','      {n.built&&<p><b>已建模　</b>{n.built}</p>}\n      {n.design&&'))

