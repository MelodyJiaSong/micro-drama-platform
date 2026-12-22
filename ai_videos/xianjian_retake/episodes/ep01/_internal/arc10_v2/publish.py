from copy import deepcopy
from pathlib import Path
import json
import re
from join import work,root,drama,previews,folder,read,save,sha,url,probe,ff

titles=['','三更之约','我也会去','她也只有我','断锤','我有名字','既不回头','我忘了什么','一杯酒的约定','哪一个岛','答应我']
ranges=[(0,0),(1,6),(7,22),(23,30),(31,37),(38,43),(44,47),(48,52),(53,59),(60,66),(67,73)]
parts={f's{s}':n for n,(first,last) in enumerate(ranges) if 1<=n<=6 for s in range(first,last+1)}
navfile=next(drama.glob('2_*/_internal/review_navigation.json'))
musicfile=drama/'_internal/music/catalog.json'

def title(n):
    return f'第 {n} 集 · '+titles[n]

def board(n):
    return previews/f'ep{n:02}_board_v2' if n!=1 else previews/'abyss_review_s1_s6'

def sections(n,entries):
    out={'items':[],'chapters':[],'cues':[]}
    lineage=[]
    total=0
    for key,lo,hi,typ in entries:
        path=previews/key/typ
        data=read(path)
        media=data['video' if typ=='preview.json' else 'audio']
        end=data['duration'] if hi is None else hi
        digest=sha(media)
        assert digest==data.get('sha256',digest)
        lineage.append(dict(source=key,file=media,sha256=digest,manifest_sha256=sha(path),start=lo,stop=end,at=total))
        for kind in out:
            for row in data.get(kind,[]):
                if not lo-1e-5<=row['t']<end-1e-5:
                    continue
                x=deepcopy(row)
                for f in [x]+x.get('frames',[]):
                    for k in ('t','end','photoAt'):
                        if k in f:f[k]=f[k]-lo+total
                if kind=='chapters':
                    x.pop('sourceBoard',None)
                    x['title']=re.sub(r'^第\s*\d+\s*集',f'第{n}集',x['title'])
                elif kind=='items' and n==10:
                    label=f"G{int(x['chapter'][1:]):03}"
                    if not x['title'].startswith(label):x['title']=label+' · '+x['title']
                    x.pop('badge',None)
                out[kind].append(x)
        total+=end-lo
    first,last=ranges[n]
    assert [x['id'] for x in out['chapters']]==[f's{i}' for i in range(first,last+1)]
    for a,b in zip(out['items'],out['items'][1:]):
        assert abs(a['end']-b['t'])<.001,(a['end'],b['t'])
        a['end']=b['t']
    assert abs(out['items'][-1]['end']-total)<.001
    assert all(-.001<=x['t']<x['end']<=total+.001 for x in out['items']+out['cues'])
    return out,total,lineage

def film(n):
    old=n+(n>2)
    pieces=[(f'ep{old:02}_arc_v1',0,None)]
    if n==2:pieces.append(('ep03_arc_v1',0,None))
    if n==10:pieces=[('game_arc_10',0,None),('game_arc_11',0,65.7)]
    dest=folder(n)
    dest.mkdir(exist_ok=True)
    src=read(previews/pieces[0][0]/'preview.json')
    out,length,log=sections(n,[(k,l,h,'preview.json') for k,l,h in pieces])
    if len(pieces)>1:
        receipt=read(work/f'join{n}.json')
        video=(dest/(dest.name+'.mp4')).as_posix()
        assert receipt['inputs']==[s['sha256'] for s in log] and receipt['sha256']==sha(video)
    else:video=src['video']
    mode={1:'动态试剪',2:'动态试剪转有声分镜'}.get(n,'有声分镜' if n<=6 else '实机剧情剪辑')
    notes=src['notes']
    if n==2:
        notes[0]['items']=['从婶婶递给他五十文，到香兰喊他回家。留意小虎求药的故事怎样变成逍遥自己的选择。','05:08 从果摊转到酱摊，画面由动态试剪转入有声分镜。S19 第 2–4 镜、S20 第 5 镜暂缺配音，保留字幕和配乐。','本版待导演审看，未独立审片、未锁片。']
    elif n==10:
        notes=[dict(title='重返仙灵岛',items=['从密道离开客栈，重走水月宫。姥姥临终托付，灵儿在墓前拜别。逍遥请她先住进自家客栈。','G067–073 实机原画、原声与对白框，仅供剧情审看。尚无剧版分镜，未独立审片或锁片。'])]
    links=[dict(label=('上一集' if i<n else '下一集')+f' · EP{i:02} '+titles[i],href=url(i)) for i in [n-1,n+1] if 1<=i<=10]
    if n<=6:links.append(dict(label='本集有声故事板',href='/episode-preview?path='+board(n).as_posix()+'&audio=1'))
    out.update(title=title(n),part=f'ep{n:02}',version=dest.name,tagline=f'仙剑奇侠传 · EP{n:02} · {mode} v2 · 待审',duration=length,lang='zh',video=video,sha256=sha(video),notes=notes,navigation=links)
    save(dest/'preview.json',out)
    save(work/f'ep{n:02}.json',dict(spans=log,sha256=out['sha256'],preview_sha256=sha(dest/'preview.json')))
    print(n,title(n),length,len(out['items']))

def boards():
    src=['ep02_market_s7_s16','ep03_passage_s17_s21','ep04_passage_s22_s27','ep05_passage_s28_s37','x48_review_s38_s43','x48_review_s44_s47']
    pieces={2:[(0,0,None),(1,0,None),(2,0,15.25)],3:[(2,15.25,None),(3,0,54.375)],4:[(3,54.375,None)],5:[(4,0,None)],6:[(5,0,None)]}
    for n,entries in pieces.items():
        dest=board(n)
        (dest/'_internal').mkdir(parents=True,exist_ok=True)
        out,length,log=sections(n,[(src[i],lo,hi,'audio_preview.json') for i,lo,hi in entries])
        audio=dest/'_internal/review.m4a'
        if n==2:
            listing=work/'board02.ffconcat'
            lines=['ffconcat version 1.0']
            skip=[]
            packets=0
            for span in log:
                f=Path(span['file']).resolve()
                if packets:skip.append(f'eq(n,{packets})')
                lines.extend([f"file '{f.as_posix()}'",f"duration {span['stop']:.9f}"])
                packets+=int(probe(f)['streams'][0]['nb_frames'])
            listing.write_text('\n'.join(lines)+'\n',encoding='utf8')
            ff('-copyts','-f','concat','-safe','0','-i',listing,'-t',str(length),'-c','copy','-bsf:a',"noise=drop='"+"+".join(skip)+"'",audio)
        elif n in [3,4]:
            ff('-i',read(folder(n)/'preview.json')['video'],'-map','0:a','-c','copy',audio)
        else:
            audio=Path(log[0]['file'])
        assert abs(float(probe(audio)['format']['duration'])-length)<.04
        out.update(title=title(n),lang='zh',kind='storyboard',part=f'ep{n:02}',eyebrow='有声故事板 · v2',duration=length,audio=audio.as_posix(),version=dest.name,navigation=[dict(label='本集剪辑审看',href=url(n))],notes=read(folder(n)/'preview.json')['notes'] if n!=2 else [dict(title='整集分镜',items=['分镜版使用原听审声轨，前十场比动态试剪短四秒。S19 第 2–4 镜、S20 第 5 镜暂缺配音。'])])
        save(dest/'audio_preview.json',out)
        save(work/f'board{n:02}.json',dict(spans=log,sha256=sha(audio),manifest=sha(dest/'audio_preview.json')))
        print('board',n,length,len(out['items']))

def menu():
    nav=read(navfile)
    music=read(musicfile)
    for f in [navfile,musicfile]:
        backup=work/('before_'+f.name)
        if not backup.exists():backup.write_bytes(f.read_bytes())
    prev=nav['scenePreviews']
    numbered={x['id']:x for x in prev if re.fullmatch(r's\d+',x['id'])}
    assert set(numbered)==set(parts)
    rows=[x for x in prev if x['id']=='s1-s47']
    cuts=[]
    for n in range(1,7):
        first,last=ranges[n]
        seg=dict(id=f's{first}-s{last}',title=title(n),part=f'ep{n:02}')
        rows.append(dict(**seg,path=board(n).as_posix(),audio=True))
        cuts.append(dict(**seg,path=folder(n).as_posix()))
        for j in range(first,last+1):
            rows.append(dict(numbered[f's{j}'],part=seg['part']))
            if j==1:rows.extend(x for x in prev if x['id']=='s1-s1')
    rows.extend(x for x in prev if not x.get('part') and x['id']!='s1-s47')
    nav['scenePreviews']=rows
    nav['sceneCuts']=cuts+[x for x in nav['sceneCuts'] if '-' not in x['id']]
    label='前十集 · 实机剧情剪辑'
    reels=[dict(id=f'g{74+i}',title=title(i),collection=label,path=folder(i).as_posix()) for i in range(7,11)]
    nav['sourceReels']=reels+[x for x in nav['sourceReels'] if x.get('collection')!=label]
    for group in ('scenePreviews','sceneCuts','sourceReels'):
        assert len({x['id'] for x in nav[group]})==len(nav[group])
    assert len(set(x['path'] for group in ('scenePreviews','sceneCuts','sourceReels') for x in nav[group]))==sum(len(nav[group]) for group in ('scenePreviews','sceneCuts','sourceReels'))
    for row in music['scenes']:
        if 'scene' in row:row['episode']=f"ep{parts[row['scene']]:02}"
    navfile.write_text(json.dumps(nav,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf8')
    musicfile.write_text(json.dumps(music,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
if __name__=='__main__':
    for n in range(1,11):film(n)
    boards()
    menu()
