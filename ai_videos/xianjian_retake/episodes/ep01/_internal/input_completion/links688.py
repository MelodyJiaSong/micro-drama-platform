from code import *
from base import *
p=w/'open_bed.py';s=p.read_text('utf-8-sig')
edit(p,(s.splitlines()[2],'''import json
owner=Path(__file__).resolve().parents[4]
catalog=json.loads((owner/'_internal/asset_registry.json').read_bytes())
project=catalog['buildings']['yuhang']['blender']
path=owner.parents[1]/next(a['path'] for a in catalog['assets'] if a['id']==project['id'])'''))
p=ui/'components/SeedanceInputsPage.tsx'
edit(p,('import { cardHref }','import { cardHref,spaceHref }'),('environment?: {instance?:string;', 'environment?: {space?:string;instance?:string;'),('      {env.instance && <span>实例','      {env.space&&<Link to={spaceHref("ai_videos/"+drama,env.space,env.instance)}>所属空间 ↗</Link>}\n      {env.instance && <span>实例'))
p=ui/'components/EnvironmentLibrary.tsx'
edit(p,('  const children=keyword?', '  const children=keyword?'),('  const links=tree.passages', '''  const links=tree.passages'''),('  const scope=(k:string)=>ids.filter(x=>spacePath(tree,x).includes(k));','''  const scope=(k:string)=>ids.filter(x=>spacePath(tree,x).includes(k));'''),('  const owned=state?.areas.find(a=>a.id===n.area);','  const owned=state?.areas.find(a=>a.id===n.area);'),('  const keyword=', '''  const keyword='''))
p=Path('tools/asset_registry.py')
edit(p,('        for p in self.passages:\n            if p.start','''        seen=set()
        for p in self.passages:
            pair=(frozenset([p.start,p.end]),p.kind)
            if pair in seen:
                raise ValueError("重复连接")
            seen.add(pair)
            if p.start'''),('        if not node.placement:\n            missing.append("空间定位待测")','''        current=node
        while current.parent:
            if not current.placement:
                missing.append("空间定位待测")
                break
            current=self.nodes[current.parent]'''))
p=Path('tools/scene_assets.py')
edit(p,('        if not use or use.home not in reg.environments:\n            continue','''        if not use or use.home not in reg.environments:
            if getattr(reg,"_spatial",None):
                raise ValueError(f"{shot.id} 镜头缺少环境资产，须先补齐")
            continue'''),('        if getattr(reg,"_spatial",None):\n            try:', '''        if getattr(reg,"_spatial",None):
            try:'''))

