"""生成 m08 与 m11 的可复算依赖差分。分项是否沿用依据原报告逐条指定。"""
from pathlib import Path
import hashlib,json,sys
H=Path(__file__).resolve().parent
OUT=H/'m11'
old={'hill':'m07','temple':'m08','shrine_hall':'m08'}
new={'hill':'m11','temple':'m11','shrine_hall':'m11'}
def read(f):return json.loads(f.read_text('utf-8-sig'))
def sha(f):return hashlib.file_digest(f.open('rb'),'sha256').hexdigest()
def once(path,v):
    data=json.dumps(v,ensure_ascii=False,indent=2)+'\n'
    if path.is_file():assert read(path)==v,path
    else:
        with path.open('x',encoding='utf8',newline='\n')as w:w.write(data)
def changes(a,b):return sorted(k for k in set(a)|set(b) if a.get(k)!=b.get(k))
def scoped(k):
    oldv=old[k];newv=new[k]
    site='hill' if k=='hill'else 'temple'
    out=dict(before=oldv,after=newv,inputs={})
    def pair(name):
        paths=[H/rv/(name+'.json')for rv in (oldv,newv)]
        out['inputs'][name]={f.relative_to(H).as_posix():sha(f)for f in paths}
        return [read(f)for f in paths]
    profiles=pair(site+'_verified')
    for t in profiles:
        assert not t['problems']and not t['unpacked']
    out['masters']=[s['project']for s in profiles]
    out['lights']=[s['lighting']for s in profiles] if all(len(str(s['lighting']))<2500 for s in profiles)else '详见两版 verified 中 lighting'
    assert out['masters']==[sha(H/rv/(site+'.blend')) for rv in (oldv,newv)]
    assert out['masters'][0]!=out['masters'][1]
    a,b=pair(site+'_walk')
    assert [a['project'],b['project']]==out['masters']
    assert not a['issues'] and not b['issues']
    ac,bc=pair('clearance/'+k)
    assert [ac['project'],bc['project']]==out['masters'] and not ac['issues'] and not bc['issues']
    assert all(not t['limit']for t in [ac,bc])
    anchors=[d[k]for d in pair(site+'_anchors')]
    aa,bb=[d[k]for d in pair(site+'_layout')]
    la,lb=pair(site+'_lenses')
    assert not la['issues']and not lb['issues']
    q=changes(ac['access'],bc['access'])
    out['walk']=dict(changes=changes(a[k],b[k]),unchanged=a[k]==b[k],
        landingSame=len(changes(*[dict(p=t)for t in pair(k+'_landings')]))==0,
        grid=b[k]['grid'],clearance=[t[k]['extrema']['minimum'][0]for t in (a,b)],
        cells=b[k]['standing'],neighbours=b[k]['neighbours'],blocked=b[k]['blocked'])
    out['anchors']=dict(changed=changes(*anchors),same={i:t for i,t in anchors[0].items()if anchors[1].get(i)==t})
    out['layout']=dict(changed=changes(aa,bb),anchors=changes(aa['anchors'],bb['anchors']),materialsEqual=aa['materials']==bb['materials'],cameras=changes(aa['views'],bb['views']))
    out['body']=dict(sameStations=ac['stations']==bc['stations'],stations=len(bc['stations']),sameEnvelope=ac['body']==bc['body'],
            accessChanged=q,accessEqual=[p for p in bc['access']if p not in q],accessBefore=ac['access'],accessAfter=bc['access'])
    out['cameras']=dict(unchanged=la['scouts']==lb['scouts'],before=len(la['scouts']),after=len(lb['scouts']))
    assert out['body']['sameStations']and out['body']['sameEnvelope'] and out['walk']['clearance'][0]==out['walk']['clearance'][1]
    if k=='hill':
        assert out['walk']['unchanged'] and out['walk']['landingSame'] and changes(aa,bb)==['materials'] and anchors[0]==anchors[1]
        gained=set(bb['materials'])-set(aa['materials'])
        assert len(gained)==4 and all('叶脉'in n for n in gained)and set(aa['materials'])<=set(bb['materials'])
        out['layout']['newMaterials']=sorted(gained)
        detail=read(H/'m11/surface.json')
        assert detail['source']==sha(H/'m09/hill.blend')and detail['project']==out['masters'][1]
        assert set(detail['materials'])==set(bb['materials']) and detail['script']==sha(H/'surface735.py')
        assert detail['plants']=={n:z['after']for n,z in read(H/'m09/plants.json')['plants'].items()}
        out['inputs']['materialEvidence']={f:sha(H/f)for f in ['m09/plants.json','m11/surface.json','m11/山径画面差值.json']}
        assert set(q)=={'龙涎草','止血草'}
    else:
        u,v=pair('threshold')
        assert u['door']==v['door'] and u['windows']!=v['windows']
        out['transition']=dict(doorSame=True,width=v['door']['width'],height=v['door']['height'],windowCount=[len(u['windows']),len(v['windows'])],windowsSame=False)
        if k=='temple':
            assert not q
            assert {'石井','矮几','白瓶','浅盘','枯木'}.issubset(out['anchors']['same'])
            assert set(out['body']['accessEqual'])=={'石井','矮几','白瓶','浅盘'}
            assert not out['walk']['landingSame']and out['layout']['cameras']==['front']
        else:
            assert out['walk']['unchanged']and out['walk']['landingSame'] and aa['views']==bb['views']
            name='西墙矮方木件'
            assert out['anchors']['changed']==out['layout']['anchors']==[name]
            assert name in q and set(ac['access'])|{name}==set(bc['access'])
            assert all(z['measures'][0]['ability'] for z in bc['access'].values())
            assert len(bc['westWood'])==4 and all(x['station']['turn'] and x['station']['clearance'][0]>=0 for x in bc['westWood'])
            patch=read(H/'m11/fixture.json')
            assert patch['project']==out['masters'][1] and patch['script']==sha(H/'fixture743.py')
            out['wood']=dict(newAnchor=bb['anchors'][name],floor=patch['opened']['floor'],stations=bc['westWood'],
              evidence={f:sha(H/f)for f in ['m11/fixture.json','m11/west.json','evidence/resume743/west_wood/walk.json']})
            out['layout']['newMaterials']=sorted(set(bb['materials'])-set(aa['materials']))
    return out
def main():
    result={k:scoped(k) for k in new}
    x,y=[read(H/v/'joined.json')for v in ('m08','m11')]
    assert changes(x,y)==['instances']and not y['issues']and y['maxSeamAfterSnap']==0 and len(y['crossings'])==445
    result['joint']=dict(sameExceptProjects=True,files={v+'/joined.json':sha(H/v/'joined.json')for v in('m08','m11')},
        vertices=y['sharedVertices'],samples=len(y['crossings']),error=y['maxSeamAfterSnap'])
    target=OUT/'两版依赖实测.json'
    once(target,result)
    print(target.name,sha(target))
    for k in new:
        print(k,result[k]['walk']['unchanged'],result[k]['layout'],result[k]['body']['accessChanged'])
if __name__=='__main__':main()
