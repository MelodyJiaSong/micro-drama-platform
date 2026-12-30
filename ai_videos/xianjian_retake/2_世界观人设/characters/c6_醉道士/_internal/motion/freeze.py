"""本人物已有实机原件的封存核对。保留每次独立输入、画面时钟与判读边界。"""
from book import *
BASE_KEYS=['baseline','repeat']
LIMITS={
'teach':'一式的剑阵可数，出剑来源、手别、深度和是否足底承托未明。',
'first':'弟子在客房用术。并非遍历所有路线，不能推断师父菜单。',
'beg':'重心与手指的微小动作无法从静态对话帧确认。',
'drink':'身份和耗物可复核。溶变前后不同，接壶路径未见。',
'canal':'河面与岸上切换，打捞入水动作不完整。',
'altar':'约束和伏案可见。不可见的元神只据后续自述。',
'sleep':'已在伏案状态，再问仍睡。没有入睡时刻的新证据。',
'forest':'救场、化蝶与飞行可辨。未见落剑者在天上如何出手，巨葫芦来源和起降过程也未明。',
'warning':'关于称呼和门规，未演示攻击。',
'hall':'对话关系明确，老动作的具体手势只作表演设计。',
'ask':'一次短询问，不等于改变师承。',
'gift':'授法和赠物事件可追溯。未见一套独立的师父发招动画。',
'parting':'再问地点仍在，不能断言他立即离开。',
'trial':'弟子三术实测，禁地战场限定。未用尽九次，不由此断言全局剩余次数。'}
def check(batch,key):
    q=HOME_R/batch/key
    r=load(q/'receipt.json');s=load(q/'scan.json');v=load(q/'video.json')
    assert r['save']==digest(BASE[key])==r['hashes']['1.rpg']
    assert r['exe']==digest(ROOT/r['engine'])
    assert s['raw']==v['source']==r['hashes']['frames.dat']
    assert v['sha256']==digest(q/'play.mp4')
    for name,fp in r['hashes'].items():assert digest(q/name)==fp,(batch,key,name)
    with (q/'scan.csv').open(encoding='utf-8-sig') as f:times=[int(x['ms']) for x in csv.DictReader(f)]
    assert len(times)==s['frames'] and times==sorted(times)
    return (r,s,v,times)
def freeze():
    fd=M/'checks'/'baseline'
    fd.mkdir(parents=True,exist_ok=True)
    sources={}
    for key in names:
        lines=['# '+names[key],'',LIMITS[key],'']
        rec={}
        for b in BASE_KEYS:
            r,s,v,times=check(b,key);rec[b]=r
            q=HOME_R/b/key
            for t in ('receipt.json','scan.csv','video.json','play.mp4','selection.tsv','frames.dat','events.tsv','inputs.txt','1.rpg','2.rpg'):
                sources[(q/t).relative_to(M).as_posix()]=r['hashes'].get(t) or (v['sha256'] if t=='play.mp4' else digest(q/t))
            lines+=['## '+b+'　'+r['start'],'',ref(q/'play.mp4','完整原速')+'　F0–'+str(s['frames']-1)+'　'+stamp(key,s['frames']-1,b),'',
                r['source']+'　'+r['save'],'',' → '.join(r['inputs']),'',
                '原件　'+s['raw'],'','查看片　'+v['sha256'],'','状态与数据指纹　'+digest(q/'receipt.json'),'']
        x,y=rec.values()
        assert x['data']==y['data'] and x['exe']==y['exe'] and x['initial']==y['initial']
        assert x['start']!=y['start'] and x['inputs']!=y['inputs']
        lines+=['## 已见与未知','']
        for idx,(item,k,title,fields) in enumerate(rows,1):
            if k!=key:continue
            ns,labels=decode(fields)
            card=dest(item)/'ref'/f'G{idx:02d}_{key}.png'
            assert card.exists()
            sources[os.path.relpath(card,M).replace('\\','/')]=digest(card)
            lines+=[item+' · '+title,'','　'.join(f'F{n} {stamp(k,n)} {note}' for n,note in zip(ns,labels)),'']
        out=fd/(key+'.md')
        body='\n'.join(lines).strip()+'\n'
        if out.exists():assert out.read_text(encoding='utf8')==body
        else:textfile(out,body)
        sources[out.relative_to(M).as_posix()]=digest(out)
        print(key,'两份通过',flush=True)
    for batch,key in [('control','drink'),('control','trial'),('decline','canal')]:
        check(batch,key)
        for f in ('receipt.json','video.json','scan.csv'):
            p=HOME_R/batch/key/f;sources[p.relative_to(M).as_posix()]=digest(p)
    of=fd/'SHA256SUMS'
    body='\n'.join(fp+'  '+fn for fn,fp in sorted(sources.items()))+'\n'
    if of.exists():assert of.read_text(encoding='utf8')==body
    else:textfile(of,body)
    print('冻结',len(sources),digest(of),flush=True)
if __name__=='__main__':freeze()
