"""在新的 G06 中保留每帧的原始全屏像素。只换图注和补首尾时钟。"""
from visible129 import *
from match129 import check,REVPLAYS
from book import textfile,load
memo=load(HOME/'checks/observed/v04.json')
for i in (6,):
    a,key,title,fields=rows[i-1]
    f=open_take('baseline',key)
    try:
        ns,notes=decode(fields);file=path(i)
        assert sorted(set(ns))==ns and max(ns)<f.n and file.parent.name=='v05'
        org=memo[file.name]
        byframe={e['frame']:e for e in org['selected']}
        assert set(byframe)<=set(ns)
        assert digest(dest(a)/org['file'])==org['sha']
        if not file.exists():plate(f,ns,file,4,1,notes)
        second=HOME/'work'/('checked_v05_'+file.name)
        plate(f,ns,second,4,1,notes)
        assert digest(second)==digest(file)
        obs=[dict(frame=n,ms=int(f.ts[n]),caption=label,pixels=hashlib.sha256(f.frame(n)[:,:,:3].tobytes()).hexdigest()) for n,label in zip(ns,notes)]
        for row in obs:
            if row['frame']in byframe:
                prev=byframe[row['frame']]
                assert row['ms']==prev['ms'] and row['pixels']==prev['pixels']
        memo[file.name]=dict(cue=a,clip=key,file=str(file.relative_to(dest(a)).as_posix()),sha=digest(file),timebase='baseline',previous=digest(dest(a)/'ref'/file.name),clock=digest(HOME_R/'baseline'/key/'scan.csv'),selected=obs)
    finally:f.close()
extra={}
for key in ('altar',):
    take=REVPLAYS.get(key,'repeat')
    sel=[e for j in memo.values() if j['clip']==key for e in j['selected']]
    table=check(key,take,[x['frame']for x in sel])
    assert table['matched']==table['n']
    for row in table['samples']:assert any(e['frame']==row['base']and e['pixels']==row['basePixels']for e in sel)
    table.update(clip=key,batch=take)
    file=HOME/'checks/observed'/('v05match_'+key+'.json')
    textfile(file,json.dumps(table,ensure_ascii=False,indent=2));extra[key]=digest(file)
file=HOME/'checks/observed/v05.json'
assert len(memo)==37
if file.exists():assert load(file)==memo
else:textfile(file,json.dumps(memo,ensure_ascii=False,indent=2))
print('总取样',sum(len(j['selected']) for j in memo.values()),'去重',len({(j['clip'],e['frame'])for j in memo.values()for e in j['selected']}),extra)
