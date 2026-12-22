"""Non-destructive QC of the staged episode and the actual delivered files. No models."""
from shared import *
import math,collections
import numpy as np
from probe import problems
from PIL import Image
from markers import get_pack
def validfeet(f):
    a=f['anchors']
    b=a['blade'];x,y=b['origin']
    return len(a['feet'])==2 and all(abs(v-(y-9*b['r']/1.14+(u-x)*math.tan(b['a'])))<.1 and -140<(u-x)/b['r']<228 for u,v,z in a['feet'])
def wrist(r):
    return 0<r['span']<=185 and math.dist(np.array(r['elbow'])*.15+np.array(r['end'])*.85,r['wrist'])<.001
def pot(f):
    s,n=map(int,f['key'].split('.'))
    return len(f['anchors']['jugs'])==int(s==4 and n>=6 or s==5 and n>=3 or s==6 and n<=9)
def labeled(st,main,cover,imgs):
    return (st.get('reviewOnly')==True and all(v.get('reviewOnly') for v in st.get('inserts',[]))
            and [st['image']['path']]+[v['path'] for v in st.get('inserts',[])]==imgs and
            st['generationPacks']==[get_pack(main,'main'),get_pack(cover,'cover')])
def check():
    ct.NEXT=dest
    data=read(work/'frames.json')
    frames=[f for fs in data.values() for f in fs]
    issues=collections.defaultdict(list)
    stats=collections.Counter()
    def expect(code,ok,where):
        stats[code]+=1
        if not ok:issues[code].append(where)
    expect('baseline',bool(read(work/'before.json')) and not problems(frames),problems(frames))
    expect('frameCount',len(frames)==183 and len(data)==93,len(frames))
    for f in frames:
        k=f['key'];name=Path(f['image']).stem;tr=f['anchors']
        cx,cy,z=tr['camera']
        for head in tr['heads']:
            x,y,_=head['head']
            expect('framing',f.get('insert') or (abs(x-cx)+head['r']<640/z and abs(y-cy)+head['r']<360/z),name)
        for arm in tr['arms']:
            expect('wrist',wrist(arm),name)
        if k=='1.24' and f['beat'] in ('踏剑','失衡','压低重心','站稳','加速','穿云','掠过山巅','俯冲','洞口','入洞'):
            expect('foot',validfeet(f),name)
        if k=='1.25' and f['beat']!='梦醒':
            expect('cliff',tr.get('swordTip')==data[k][0]['anchors']['swordTip'] and tr.get('blade')==data[k][0]['anchors']['blade'],name)
        if k=='1.2':
            expect('bed',any(r['elbow']==tr['elbow'] for r in tr['arms'] if r['n']==1) and 295<tr['elbow'][1]<340,name)
        if k in ('1.7','1.13','1.14'):
            hand=next(a for a in tr['arms'] if a['near'] and a['n']==2)
            expect('hold',math.dist(hand['end'],tr['grip'])<.01,name)
        if k=='5.7':
            mouth=next(h for h in tr['heads'] if h['n']==6)['mouth']
            expect('sip',math.dist(mouth[:2],tr['jugs'][0]['mouth'][:2])<.1,name)
        if f.get('pot','').startswith('共'):
            expect('handover',sum(math.dist(a['end'][:2],tr['jugs'][0]['handle'][:2])<=16 for a in tr['arms'] if a['near'])==2,name)
        expect('jug',pot(f),name)
        if tr['jugs']:
            with Image.open(root/f['image']) as pic:expect('porcelain',ct.glaze(pic)==1,name)
        if k.startswith('6.') and 3<=int(k.split('.')[1])<=9:expect('empty',tr['jugs']==data['6.2'][-1]['anchors']['jugs'],name)
        if k.startswith('3.') or k in ('2.20','2.21','2.22','5.5','5.6','5.7','5.8','5.9') or k.startswith('6.') and int(k.split('.')[1])<=6:
            expect('posture',any(a[0]==6 and a[-1] in ['beg','seat','give','sip','drink'] for a in f['actors']),name)
        if k=='2.1':expect('rope',len(tr['ends'])==2 and tr['ends']==tr['rope'],name)
    board=read(folders()[2])
    movie=read(dest/'preview.json')
    reel=read(dest/'audio_preview.json')
    arc=read(ep/'previews/arc_s1_s47_blocking_v3/audio_preview.json')
    expect('navigation',arc['items'][:93]==reel['items'] and len(arc['items'])==399, 'board')
    expect('cut',read(work/'media.json')['sha']==movie['sha256']==sha(root/movie['video']), 'mp4')
    for f,c in zip(frames,read(work/'cuts.json'),strict=True):
        expect('screen',c['image']==f['image'] and sha(root/f['image'])==c['sha256'] and f['referenceUse']=='review-only' and c['start']==round(f['t']*30),f['image'])
    banned={sha(root/f['image']) for f in frames}
    banned.update(sha(t) for n in range(1,7) for t in (ep/'scenes'/f's{n}'/'groups').glob('*/board.png'))
    images=set()
    for sc,card in zip(read(ep/'prompts.json')['content']['scenes'],board['scenes'][:6],strict=True):
        index={k:g['id'] for g in sc['groups'] for k in g['shots']}
        for st in card['shots']:
            key='ep1_'+sc['id']+'_'+st['id']
            paths=[f['image'] for f in data[short(key)]]
            expect('label',labeled(st,index[key],key,paths),key)
            for p in st['generationPacks']:
                for im in p['images']:
                    file=root/im['path'];images.add(file)
                    expect('upload',file.is_file() and sha(file) not in banned and im['tag'].startswith('@图片'),im['path'])
    for file in images:
        with Image.open(file) as pic:pic.verify()
    st=board['scenes'][0]['shots'][0]
    def first(row):return labeled(row,'ep1_s1_g1','ep1_s1_st1',[f['image'] for f in data['1.1']])
    assert first(st)
    faulty=deepcopy(st);faulty['generationPacks'][0]['images'][0]['path']=st['image']['path']
    wrong=deepcopy(st);wrong['generationPacks'].reverse()
    two=deepcopy(data['4.11'][0]);two['anchors']['jugs']*=2
    hover=deepcopy(next(f for f in frames if f['beat']=='踏剑'));hover['anchors']['feet'][1][1]-=17
    bent=deepcopy(data['1.13'][0]['anchors']['arms'][0]);bent['wrist'][1]+=15
    reject=dict(substitution=not first(faulty),mixedOrder=not first(wrong),missingMark=not first(dict(st,reviewOnly=False)),double=not pot(two),hover=not validfeet(hover),wrist=not wrist(bent))
    assert all(reject.values())
    report=dict(issues=issues,stats=stats,rejected=reject,images=len(images))
    save(work/'geometry_labels.json',report)
    print(dict(stats),len(images),{k:v[:4] for k,v in issues.items()})
    assert not issues
if __name__=='__main__':check()
