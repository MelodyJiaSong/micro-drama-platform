"""从本组正在审核的版本生成只读勘景数据。每张图复查实际内容、工作底本和登记。"""
from functools import lru_cache
from pathlib import Path
from datetime import datetime
import json,os,hashlib
import walk_nav as n
import ledger as L
from handover import route,slug
root=L.root.resolve()
dest=root/'reconciliation/navigation/gallery.json'
read=L.loadfile
@lru_cache(maxsize=None)
def digest(p):
    with p.open('rb')as f:
        return hashlib.file_digest(f,'sha256').hexdigest() if hasattr(hashlib,'file_digest') else hashlib.sha256(f.read()).hexdigest()
def check(ref,project=None):
    p=Path(ref['path']).resolve()
    assert p.is_relative_to(root) and p.is_file() and digest(p)==ref['sha256'],p
    result=dict(path=p.relative_to(Path.cwd()).as_posix(),sha256=ref['sha256'])
    if project:
        data=read(p.with_suffix('.json'))
        assert data['image']==digest(p) and data['project']==project,(p,project)
        result.update(lens=round(data['lens'],1),eye=[round(x,2)for x in data['eye']],mode=data['mode'],camera=data['camera'])
    return result
def build():
    dest.parent.mkdir(exist_ok=True,parents=True)
    old=digest(dest) if dest.exists()else None
    targets=n.catalog()
    history=read(root/'review/history_v2.json')
    editions=L.versions()
    assets={a['id']:a for a in L.reg['assets']}
    groups={}
    for inst,space,title,cards in L.sites():
        initial=root/'kits/v2'/(inst+'_'+L.reg['environments'][cards[0]]['area']+'.json')
        kp=L.edition_kit(history.get(inst+'/'+space,[]),initial)
        kit=read(kp)
        project=check(kit['project'])
        assert Path(project['path']).parent.name==editions[inst]
        item=groups.setdefault(inst,dict(id=inst,site=slug[L.official(inst)],state=L.reg['buildings'][inst]['state'],version=editions[inst],
          url=targets[inst+'@instance']['url'],sha=project['sha256'],cameras=[]))
        assert item['sha']==project['sha256']
        inspect=[dict(key=key,**check(photo,project['sha256']))for key,photo in kit['details'].items()]
        for cam in cards:
            assert L.valid_state(inst,cam,kit,assets,project['sha256']),(inst,cam)
            t=targets[inst+'@'+cam]
            row=kit['cameras'][cam]
            assert t['url']==row['url']
            pairs=[]
            for v in L.directions:
                lab=L.labels[v]
                ref=check(row['views'][lab])
                shot=check(row['comparisons'][lab],project['sha256'])
                assert ref['path']in t['files']
                pairs.append(dict(label=lab,photo=ref,render=shot))
            item['cameras'].append(dict(id=cam,room=title,name=t['title'],url=t['url'],pairs=pairs,details=inspect,chapter=kit['chapter'],before=kit['before']))
        print(inst,space,len(cards),len(inspect),flush=True)
    assert len(groups)==13 and sum(len(a['cameras'])for a in groups.values())==42
    assert editions==L.versions() and history==read(root/'review/history_v2.json')
    data=dict(updated=datetime.now().strftime('%Y-%m-%d %H:%M'),groups=[groups[i]for i in route])
    tmp=dest.with_suffix('.tmp')
    tmp.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    assert (hashlib.sha256(dest.read_bytes()).hexdigest()if dest.exists()else None)==old
    os.replace(tmp,dest)
    print(dest.stat().st_size,hashlib.sha256(dest.read_bytes()).hexdigest(),flush=True)
if __name__=='__main__':build()
