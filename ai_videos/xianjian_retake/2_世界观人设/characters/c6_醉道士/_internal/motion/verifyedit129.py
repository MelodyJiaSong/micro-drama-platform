"""v008 从下载包重开后，比较实际动作轨迹和编辑窗口，不修改未变的旧版导出。"""
from book import *
from edition import SET7, KEEP
from checks import project, refhash
from quality import readcsv
from pack import U
from zipfile import ZipFile
rev='v008'
folder=M/'takes'/rev
clean=M/'takes/v008_clean'
audit=M/'checks'/rev/'edit_reopen.json'
old=load(M/'takes/v007/source.json')
new=load(folder/'source.json')
changed={'Assets/C6/Performance.cs','Assets/C6/Score.cs','Assets/C6/Stage.cs','Assets/Editor/Export.cs','README.md'}
touch={'k6002','k6003','k6004'}
same=['pose.csv','contact.csv','swords.csv','screen.csv']
def sourceproof():
    assert set(new['hashes'])==set(old['hashes'])
    diff={p for p,h in new['hashes'].items() if old['hashes'][p]!=h}
    assert diff==changed
    assert digest(C/old['artifact'])==old['archiveSha']
    result=project(rev)
    assert result['archive']=='96595ad3caf0726d014f7cc1ae01f70402787a565ee6c22ef6bd39139e8eb88b'
    return result
def trackdiff(a,b,k):
    out={}
    for p in same:
        before=digest(a/p);after=digest(b/p)
        delta=[]
        if before!=after:
            assert k=='k6003'
            aa=readcsv(a/p);bb=readcsv(b/p)
            assert len(aa)==len(bb)==354
            delta=[i for i,(left,right) in enumerate(zip(aa,bb))if left!=right]
            assert delta==list(range(215 if p=='screen.csv'else 0,242)),p
        out[p]=dict(previous=before,current=after,difference=[delta[0],delta[-1]] if delta else [])
    if k=='k6003':
        assert out['swords.csv']['difference']==[]
        s=readcsv(b/'screen.csv')
        assert all(not n['top'] and not n['bottom'] for n in s[:215])
        assert [i for i,r in enumerate(s) if r['top'] and float(r['top'])>1]==list(range(215,228))
        assert float(s[215]['bottom'])==.9733 and float(s[228]['top'])==.9997
        assert all(float(s[i+1][part])<float(s[i][part])for part in ['top','bottom']for i in range(215,241))
    p,q=[(d/'probe.txt').read_text(encoding='utf8').splitlines()for d in [a,b]]
    assert p[1:]==q[1:] and .058947<float(q[0].split()[-1])<.058952
    return dict(data=out,probeBefore=p[0],probeNow=q[0],peak=q[1].split(',')[0])
def edittrace(b,k,rows):
    d=b/'edit-trace';p=load(d/'restored.json')
    assert p['fx'] and p['response'] and not p['white'] and not p['bare'] and p['seed']==43
    center=250 if k=='k6003'else 82
    assert abs(p['adjustment']-.81)<.00001 and abs(p['falloff']-.48)<.00001 and abs(p['offsetTime']*30-center)<.0001
    for field,expected in [('handOffset',[.021,.033,-.019]),('leftOffset',[-.011,.006,.003]),('gazeOffset',[1.,4.,-1.])]:
        assert math.dist([p[field][axis] for axis in 'xyz'],expected)<.00001
    act=readcsv(d/'pose.csv');assert len(act)==len(rows)
    delta=[i for i,(a,c)in enumerate(zip(act,rows)) if a!=c]
    assert delta==[i for i in range(len(act)) if abs(i/30-p['offsetTime'])<p['falloff']]
    def magnitude(pos,idx):
        return math.dist([float(rows[idx][pos+axis])for axis in 'XYZ'],[float(act[idx][pos+axis])for axis in 'XYZ'])
    for i in delta:
        for name in ['hip','rFoot','lFoot','neck','rShoulder','lShoulder','camera']:
            assert magnitude(name,i)==0,(name,i)
    probe={n:round(magnitude(n,center),7) for n in ['rPalm','lPalm','look']}
    assert .0001<probe['rPalm']<.04 and .0001<probe['lPalm']<.015 and probe['look']>0,probe
    return dict(layer=digest(d/'restored.json'),pose=digest(d/'pose.csv'),window=[delta[0],delta[-1]],center=center,actual=probe)
def verify():
    claim=sourceproof()
    results={}
    for k in SET7+KEEP:
        prev='v006' if k in KEEP else 'v007'
        a=M/'takes'/prev/k;b=clean/k
        assert claim['tool'][3] in (b/'verify.ok').read_text(encoding='utf8')
        checks=trackdiff(a,b,k)
        rows=readcsv(b/'pose.csv')
        trace=readcsv(b/'adjustments.csv')
        assert len(trace)==len(rows)>0
        for i,n in enumerate(trace):
            assert int(n['frame'])==i
            assert all(n[tag]=='pass' for tag in ('zeroEdit','outsideWindow','gazeOnly'))
            for side in ('right','left'):
                v=float(n[side]);w=float(n[side+'Half'])
                assert .058946<v<.058953 and abs(w*2-v)<.000005,(k,i,v,w)
        if k in touch:
            for p in same+['probe.txt']:
                assert digest(b/p)==digest(folder/k/p)
        checks.update(previous=prev,delivery=rev if k in touch else prev,frames=len(trace),adjustments=digest(b/'adjustments.csv'),
                    firstProbe=digest(b/'probe.txt'),flag=digest(b/'verify.ok'),zero=True,outside=True,gaze=True,
                    fullRange=[min(float(n[s])for n in trace for s in ['right','left']),max(float(n[s])for n in trace for s in ['right','left'])])
        if k in ['k6002','k6003','a612']:checks['custom']=edittrace(b,k,rows)
        results[k]=checks
        print(k,len(trace),checks.get('custom',{}).get('actual',''),flush=True)
    out=dict(project=claim,files=sorted(changed),entries=results,total=sum(q['frames'] for q in results.values()))
    out.update(reference=refhash(out),state='通过')
    textfile(audit,json.dumps(out,ensure_ascii=False,indent=2))
    print('编辑检查通过',out['total'],'帧',digest(audit),flush=True)
    return out
def update():
    j=load(audit)
    assert j['state']=='通过' and j['project']==sourceproof() and len(j['entries'])==21
    for name,sha in old['hashes'].items():assert digest(U/name)in {sha,new['hashes'][name]},name
    with ZipFile(C/new['artifact'])as z:
        for name in sorted(changed):
            f=U/name
            if digest(f)==new['hashes'][name]:continue
            assert digest(f)==old['hashes'][name]
            stage=M/'work'/(f.name+'.v008.patch')
            stage.write_bytes(z.read('C6Motion/'+name))
            assert digest(stage)==new['hashes'][name] and digest(f)==old['hashes'][name]
            os.replace(stage,f)
    for name,sha in new['hashes'].items():assert digest(U/name)==sha,name
    print('工作工程与发行包全部一致',len(new['hashes']),flush=True)
if __name__=='__main__':
    if '--apply-verified' in sys.argv:update()
    else:verify()
