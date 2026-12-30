from playreview import root,M,C,cues,getV
from pathlib import Path
import sys, json,hashlib, re
from PIL import Image,ImageChops
import numpy as np
from scan import open_take
def sha(f):
    with f.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
old=json.loads((root.parent/'evidence.json').read_text('utf8'))
extra=json.loads((root.parent/'extra.json').read_text('utf8'))
evidence={}
for i in ['a612',*cues]:
    now=C/'actions'/i/(i+'.md')
    path=M/'history'/'v006'/i/(i+'.md')
    assert old[i][now.relative_to(C).as_posix()]==sha(path)
    d=getV(i)
    page=now.read_text('utf8')
    plate=next((d.parents[1]/'observed'/'v02').glob('G*.png'))
    imgs={f.relative_to(C).as_posix():sha(f) for f in [now,path,plate,*d.glob('*.png'),*d.glob('*.mp4')]}
    dif=[Path(k).name for k,v in imgs.items() if v!=old[i].get(k.replace('v007','v006'))]
    if i=='a612': assert set(dif)==set(['a612.md','G19_drink.png']),dif
    assert plate.relative_to(C).as_posix() in page
    v='v006' if i=='a612' else 'v007'
    for f in [d/'color.mp4', d/'white.mp4',M/'takes'/v/i/'pose.csv',M/'takes'/v/i/'contact.csv', M/'takes'/v/i/'swords.csv',C/'motion'/v/('C6Motion_J43_'+v+'.zip')]:
        assert sha(f) in page,f
    rows=[j for j in page.splitlines() if re.match(r'^F\d+',j)]
    fs=re.findall(r'F(\d+)\s+(\d+):(\d+)\.(\d+)\s+([^\u3000\n]+)','\n'.join(rows))
    k=plate.stem.split('_')[-1]
    data=open_take('baseline',k)
    p=Image.open(plate).convert('RGB')
    lst=[]
    for j,(nu,mm,ss,ms,label) in enumerate(fs):
        t=int(mm)*60000+int(ss)*1000+int(ms)
        u=int(nu)
        assert int(data.ts[u])==t
        x=6+j%4*326;y=6+j//4*248
        n=int(np.count_nonzero(np.asarray(p.crop((x,y,x+320,y+200)))!=np.asarray(data.still(u).convert('RGB'))))
        assert n==0,(i,u,n)
        lst.append(dict(frame=u,ms=t,differentChannels=n,label=label))
    data.close()
    raw=sha(data.loc/'frames.dat')
    if k in extra:assert raw==extra[k]['baseline']
    evidence[i]=dict(v=v,changed=dif,frames=lst,raw=raw,hashes=imgs)
    print(i,'parsed',len(fs),'changed',dif, 'source',raw[:10],flush=True)
(root/'matches.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding='utf8')
