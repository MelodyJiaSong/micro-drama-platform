"""在冻结显示时钟旁找同一画面。只比较本次涉及的剧情原档，不把另一个选项的画面纳入。"""
from handoff import REVPLAYS
from visible129 import rows,decode
from scan import open_take
from book import HOME_R,M,textfile,load
from pathlib import Path
import sys,json,hashlib,collections,numpy as np
def sha(f):
    with f.open('rb')as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def check(key,take,ns):
    a=open_take('baseline',key)
    b=open_take(take,key)
    try:
        # 不假定时间偏差恒定。逐帧核对变化帧中全部 320×200 像素，保留相邻候选差异。
        scans={}
        for name,f in (('baseline',a),(take,b)):
            extra=load(f.loc/'scan.json')
            assert extra['measurements']==sha(f.loc/'scan.csv') and f.n==extra['frames']
            assert extra['raw']==sha(f.loc/'frames.dat')
            scans[name]={k:extra[k] for k in ['raw','measurements','frames']}
            scans[name]['receipt']=sha(f.loc/'receipt.json')
        numbers=sorted(set(ns))
        def pixel(f,n):return f.frame(int(n))[:,:,:3]
        def fp(f,n):return hashlib.sha256(pixel(f,n).tobytes()).hexdigest()
        table=collections.defaultdict(list)
        for n in range(b.n):table[fp(b,n)].append(n)
        # 同一存档的多段静帧会产生相同画面，优先取附近稳定时差和保序的候选。
        prior=0;matches=[]
        for n in numbers:
            sig=fp(a,n)
            choices=[i for i in table.get(sig,[]) if abs(int(b.ts[i])-int(a.ts[n]))<=3000]
            memo=dict(base=n,baseMs=int(a.ts[n]),basePixels=sig)
            pool=[i for i in choices if i>prior-1]
            if not pool:
                k=min(b.n-1,int(np.searchsorted(b.ts,a.ts[n])))
                dist,nn=min((int(np.count_nonzero((pixel(b,i)!=pixel(a,n)).any(axis=2))),i) for i in range(max(0,k-50),min(k+52,b.n)))
                memo.update(match=False,nearest=nn,different=dist)
            else:
                timing=[m['deltaMs'] for m in matches[-6:] if m['match']]
                off=np.median(timing) if timing else 0
                v=min(pool,key=lambda i:abs((int(b.ts[i])-int(a.ts[n]))-off))
                assert np.array_equal(pixel(a,n),pixel(b,v))
                memo.update(match=True,repeat=v,repeatMs=int(b.ts[v]),deltaMs=int(b.ts[v])-int(a.ts[n]),different=0,candidates=len(choices))
                prior=v+1
            matches.append(memo)
        errors=[(m['base'],m['nearest'],m['different'])for m in matches if not m['match']]
        print(key,take,len(numbers),errors,flush=True)
        return dict(files=scans,matched=len(numbers)-len(errors),n=len(numbers),samples=matches)
    finally:a.close();b.close()
def go():
    ix=collections.defaultdict(list)
    for cue,key,title,fields in rows:ix[key]+=decode(fields)[0]
    report={}
    for key,ns in ix.items():
        batch=REVPLAYS.get(key,'repeat')
        f=M/'checks/observed'/('match129_'+key+'.json')
        r=check(key,batch,ns)
        r.update(clip=key,batch=batch)
        textfile(f,json.dumps(r,ensure_ascii=False,indent=2))
        report[key]=dict(batch=batch,count=r['n'],matched=r['matched'],file=f.name,sha=sha(f))
    textfile(M/'checks/observed/match129.json',json.dumps(report,ensure_ascii=False,indent=2))
    print('合计',sum(r['matched']for r in report.values()),sum(r['count']for r in report.values()))
if __name__=='__main__':go()
