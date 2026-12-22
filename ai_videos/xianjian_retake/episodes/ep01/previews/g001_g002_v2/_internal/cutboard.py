"""Assemble the review-only edition. The playable cut and full-length rehearsal have distinct clocks."""
from stage import *

FRAMES=read(HERE/'frames.json')
MATERIALS=[CAP/'G001/r01/manifest.json',*(CAP/'G002'/r/'manifest.json' for r in ('r01','r02','r03'))]
ORIG={(p.parent.parent.name,p.parent.name,i['id']):i for p in MATERIALS for i in read(p)['items']}
CUES=read(HERE/'captions.json')
REH=read(V/'timeline.json')
assert len(CUES)==63
assert sha(P/'mix.m4a')==read(HERE/'qa/alignment.json')['mix_sha256']
for p,h in FRAMES['media'].items():assert sha(REPO/p)==h,p
for p,h in FRAMES['originals'].items():assert sha(REPO/p)==h['sha256'],p
for p in [EP/'story.json',EP/'filming.json']:
    assert not read(p).get('approved_revision')
v1=read(V1/'audio_preview.json')
cut_to={
 's1.st1':['清晨的船还泊在石岸边','鱼摊上伸出两只手','井边木桶离开水面','婶婶站在床前'],
 's1.st3':['低头看见锅铲','床边一空'],
 's1.st7':['她朝床头指去','刨花还没扫掉'],
 's1.st11':['逍遥竖起剑指','婶婶望着那两根手指'],
 's1.st12':['她错开眼神','领口最后一道褶','逍遥把手放下来'],
 's1.st13':['婶婶把手收回来','他轻轻托住她的手腕','她问出了口'],
 's1.st14':['一声婶婶','等他答话','他拿一顿饭作保证'],
 's1.st17':['铲柄指向楼下','她走到门边'],
 's1.st18':['他一本正经地作揖','门缝里的光合上了'],
 's1.st21':['手掌按平暗板','把木楔推回榫眼'],
 's2.st1':['小巷里的孩子跳过长绳','客栈开门做生意'],
 's2.st8':['头领往栏杆上一靠','两个随从各看一边']}
endings={
 's1':['第二声贴近枕头','手在空腰带上一抓','落地声抢在叫屈之前','眼睛仍盯着铲子','手指快要碰到','把错推给床脚','粗木剑斜靠着木柜','手停在领口','眼尾一抬','她想起了那个人','笑容淡下去','指头松开','等他的答复','她听懂了','手又往腰上摸','木柄停了下来','红门在她身后','只剩门里的人','梯口还是黑的','脚悬着没落下去','床终于不晃了','按住右肩上的白巾'],
 's2':['看见二楼的木窗','扶手通向楼上','三个人同时回了头','她转向客人','朝客房让开一步','回头吩咐完就走','水汽从锅边冒出来','随从错开视线','空桌上还放着茶','客官两个字卡在嘴里','换上笑脸','盯着伙计要个答复','手掌拍上胸口','钱袋还悬着','手腕往下一沉','抬眼看这位大爷','钱袋贴到身前','那只手消失在门里','最后两级一跃而下','逍遥跟着她的手望过去','那个人仍然闭着眼','手指勾着钱袋的绳头']}
def reference(game,key):
    batch,item=key.split('/')
    row=ORIG[game,batch,item]
    url=GAME+game+'&view=items&category='+row['category']+'&item='+quote(key,safe='')
    return dict(scene=game,id=key,ms=row.get('at_ms'),href=url,label=row['title'])
def background(sc,i):
    if sc=='s1':return {1:'bg9',17:'bg2',18:'bg2',19:'bg3',20:'bg3',21:'bg4',22:'bg2'}.get(i,'bg1')
    return {1:'bg12',2:'bg6',7:'bg7',9:'bg6',19:'bg6',20:'bg6',21:'bg6',22:'bg6'}.get(i,'bg5')
def lighting(bg):
    if bg in ('bg9','bg12'):return '河面和石板留着清晨的浅雾，逆光照出人和屋檐的轮廓。'
    if bg=='bg7':return '灶口温黄，石墙反光隐约照见案上的菜。'
    if bg=='bg6':return '门外日光照入偏暗的堂里，门槛和桌沿留一道窄亮边。'
    if bg=='bg5':return '朝阳斜穿木格，影子切过栏杆和朱门，暗处留住眉眼。'
    if bg in ('bg3','bg4'):return '窗格斜影落在旧地板，木茬受光，暗道深处看不清。'
    return '晨光从格窗照进来，木墙反光照亮脸颊和旧麻衣的纹理。'
def part(s,d,views,i):
    sc=s['scene'];sid=s['id']
    hint=cut_to.get(sc+'.'+sid,[s['title']])
    assert len(hint)==len(views)
    first=hint[0] if len(hint)>1 else s['blocking'].rstrip('。')
    end=endings[sc][i-1]
    if d['lines']:
        ln=d['lines'][0]
        return f"0–{at(ln['start'])} 秒，{first}。{at(ln['start'])}–{at(ln['end'])} 秒，{s['delivery'].rstrip('。')}。{at(ln['end'])}–{d['duration']} 秒，{end}。",first
    middle='。试剪接上镜画外音' if s.get('voice_over') else ''
    return f"0–{d['duration']//2} 秒，{first}{middle}。{d['duration']//2}–{d['duration']} 秒，{end}。",first
def make_board():
    traces=[];documents=[];groups=[];items=[];bridge={}
    for ch in CHAPTERS:
        scene=ch['id'];meta=META[scene]
        film=[];cards=[]
        for i,(s,d,row) in enumerate(zip(S,REH['shots'],FRAMES['shots'],strict=True)):
            if scene!=s['scene']:continue
            sid=s['id'];n=int(sid[2:]);key=scene+'.'+sid
            assert row['scene']==d['scene']==scene and sid==row['id']==d['id']==f'st{len(film)+1}'
            img=primary(s);views=row['views'];g=s['game']
            assert pmp(img).is_file() and views[0]['original']==rel(img)
            refs=[reference(g,r) for r in s['refs']]+[reference('G002',r) for r in s.get('scouting',[])]
            t=s['t'];e=s['end'];duration=d['duration']
            beats,opening=part(s,d,views,n)
            direction=('楼下画外，' if key=='s1.st20' else '')+s['delivery'].rstrip('。')
            line=s['line']
            dialogue=s['speaker']+'（'+direction+'）'+'：'+line if line else ''
            bg=background(scene,n)
            common={k:s[k] for k in ('id','action','camera','point','blocking')}
            film.append(dict(common,action=s['action'].rstrip('。')+'。第 0 秒，'+opening+'。',beats=beats,duration=duration,lighting=lighting(bg),
                             dialogue=dialogue,cast=s['cast'],background=bg))
            links=[dict(label='播放本镜 · '+when(t),url=HREF+'&scene='+scene+'&shot='+sid),
                   dict(label='实机对照',url=refs[0]['href'])]
            for r in refs[1:]:
                if r['scene']==g and r['id'].startswith('r01/') and r['id'] not in ('r01/cash','r01/drunk'):continue
                links.append(dict(label=r['label'].split(' · ')[-1],url=r['href']))
            inserts=[]
            for j,v in enumerate(views[1:],1):
                if v['original']==rel(img):continue
                delta=display(v['t']-t)
                inserts.append(dict(path=v['original'],at=delta,label=at(delta)+' 秒 · '+cut_to[key][j]))
            overlap=next((x for x in S if x['take'] and x['take']==s.get('voice_over')),None)
            detail=s['change']
            if overlap:detail+=' 承接上一镜，'+overlap['speaker']+'的声音还没有停。'
            if s.get('split'):detail+=' 话音延续到下一镜。'
            notes=s['point']
            if s.get('voice_from')=='Seedance 试镜原声':notes+=' · 试镜原声'
            cards.append(dict(**common,duration=round(display(e)-display(t),2),key='ep1_'+scene+'_'+sid,beats=beats,
                dialogue=[dict(speaker=s['speaker'],direction=direction,text=line)] if line else [],
                cast=[NAMES[c]+('（画外）' if key=='s1.st20' and c=='c2' else '') for c in s['cast']],
                image=dict(path=rel(img),mtime=int(img.stat().st_mtime*1000)),framePrompt=rel(pmp(img)),shotDir=rel(folder(s)),
                sourceLinks=links,packPrompt='',inserts=inserts,adaptation=detail,handleDuration=duration))
            subtitle=(s['speaker']+('（画外）' if key=='s1.st20' else '')+'：'+line if line else '')
            if overlap:
                subtitle=overlap['speaker']+'（画外）'+'：'+''.join(c['text'] for c in CUES if c['t']<e and c['end']>t)
            items.append(dict(t=t,end=e,chapter=scene,title=sid+' · '+s['title'],subtitle=subtitle,
                          badge=at(e-t)+' 秒',image=views[0]['image'],frames=views,detail=detail,note=notes,source=refs[0]['href'],flag='pending'))
            traces.append(dict(scene=scene,shot=sid,shot_start=t,shot_end=e,point=s['point'],adaptation=detail,views=views,
                               references=refs,take=s['take'],voice_from=s.get('voice_from'),voice_over=s.get('voice_over'),
                               rehearsal_start=d['start'],rehearsal_duration=duration))
            for r in refs:
                if r['scene']==g and r['id'].startswith('r01/'):
                    ids=bridge.setdefault(g,{}).setdefault(r['id'].split('/')[1],[])
                    if sid not in ids:ids.append(sid)
        assert len(cards)==22
        documents.append(dict(**meta,background='bg1' if scene=='s1' else 'bg5',shots=film))
        groups.append(dict(**meta,total=round(sum(x['duration'] for x in cards),2),question=QUEST[scene],shots=cards))
    revision=digest({'content':story['content'],'source_revision':story['source_revision']})
    assert round(sum(sc['total'] for sc in groups),2)==display(doc['duration'])
    maps=dict(edition=P.name,manifests=[dict(path=rel(m),sha256=sha(m)) for m in MATERIALS],shots=traces)
    sb=dict(eyebrow='仙剑奇侠传 · 第一关 余杭镇',title=TITLE,version='G001 + G002 · X28 / S33',lang='zh',
       links=[dict(label='两场连看',href=HREF),dict(label='从五百文开始',href=HREF+'&scene=s2&shot=st1'),
              dict(label='卧房实录',href=GAME+'G001'),dict(label='回廊实录',href=GAME+'G002'),dict(label='读两场故事',path=rel(EP/'木头剑.md'))],
       notes=['44 镜，60 张画面。卡片按剪辑时长计，展开后可查看留足起收的排练时间。','点播放本镜听台词，点实机对照看原作。河岸、早市和井台取自另存档的走访。'],scenes=groups)
    return items,dict(content=dict(scenes=documents),source_revision=revision,approved_revision=None),sb,maps,bridge
def preview(items):
    clips=[];images=[]
    for ch,variant in ACT.items():
        code=variant.split('_')[1]
        name=ch.split('_')[1]
        actor=CHAR/ch/variant
        clip=actor/(variant+'_turntable.mp4')
        stream=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,duration','-of','json',str(clip)]))['streams'][0]
        assert (stream['width'],stream['height'])==(720,1280)
        clips.append(dict(label=f"{name} · {code} {round(float(stream['duration']))} 秒试镜",path=rel(clip)))
        for x,label in [(actor/(variant+'.png'),'定妆'),(actor/(variant.split('_')[0]+'_views.png'),'正侧背')]:
            images.append(dict(path=rel(x),caption=code+' '+name+' · '+label))
    images+=v1['images'][4:]
    images.extend(dict(path=rel(WORLD[k]),caption=label) for k,label in [('port','余杭河埠'),('market','河边鱼摊'),('well','井边人家'),
                   ('lane','竹篱里巷'),('front','客栈正门'),('hall','大堂与楼梯'),('gallery','客房外廊'),('kitchen','后厨双灶'),
                   ('guests','三个外乡人 · 试装'),('drunk','门边醉汉 · 试装')])
    assert all((REPO/o['path']).is_file() for o in images+clips)
    return dict(kind='storyboard',title=TITLE,eyebrow='仙剑奇侠传 · 第一关 余杭镇 / 两场试剪',
      tagline='一顿饭的约定，五百文的差事。60 张静帧配上对白、环境声和音乐。第二场从 01:25 开始。',
      lang='zh',audio=doc['tracks'][0]['path'],audioTracks=doc['tracks'],duration=doc['duration'],chapters=CHAPTERS,items=items,cues=CUES,images=images,
      notes=[dict(title='看人物',items=['婶婶替他抹平衣领时，手停了一下。逍遥没有拔出剑，临出门却把床脚修好了。','第二次作揖更深。到门槛这一刻，他手上还勾着钱袋的红绳。']),
             dict(title='看余杭',items=['开头沿河岸、鱼摊、井台走进卧房。第二场从跳绳的孩子看回客栈，沿楼梯上楼。','先从另一份存档走访再补画，正线停在看见醉汉的门口。未提前演两人交谈，也没有推进到下一场。']),
             dict(title='听声音',items=['第一场 00:47 至 00:58 保留 S33 和 X28 的试镜原声。其余 27 句主角对白由媒体服务参考试镜声样合成，头领 3 句用临时男声。',
                 '可切换器乐、游戏原曲和纯对白。钱袋、脚步和木门声暂用现有声音素材剪辑。','这版给你看表演、造型和剪辑节奏。S33 背面按试镜补画，人物和声音未作最终验收。'])],
      links=clips+[dict(label='读两场故事',path=rel(EP/'木头剑.md'))],
      downloads=[dict(label='离线试片包',file='G001-G002-review.zip'),dict(label='高清画面与三视图',file='G001-G002-stills.zip')],
      navigation=[dict(label='故事板',href=BOARD),dict(label='第二场',href=HREF+'&scene=s2&shot=st1'),
        dict(label='实机卧房',href=GAME+'G001'),dict(label='实机回廊',href=GAME+'G002'),dict(label='听对白',href=DRY)])
def main():
    items,film,sb,maps,bridge=make_board()
    review=preview(items)
    for sc,g in [('s1','G001'),('s2','G002')]:
        path=CAP/g/'continuity.json'
        existing=read(path)
        if sc=='s1':
            for k,ls in existing['adaptation']['links'].items():
                for sid in ls:
                    ids=bridge[g].setdefault(k,[])
                    if sid not in ids:ids.append(sid)
        elif not (HERE/'prior-g002.json').is_file():
            assert 'adaptation' not in existing
            save(HERE/'prior-g002.json',existing)
            ensure_file(HERE/'prior-g002.raw',path,{})
        if sc=='s2':F[rel(path)]=sha(HERE/'prior-g002.raw')
        assert all((g,'r01',k) in ORIG for k in bridge[g])
        existing['adaptation']=dict(episode=EP.name,preview=P.name,scene=sc,links=bridge[g])
        write_as(path,existing)
    write_as(EP/'story.json',story)
    write_as(EP/'木头剑.md',(HERE/'reading.md').read_text('utf8').replace('# 木头剑\n','# '+TITLE+'\n',1))
    write_as(EP/'filming.json',film)
    write_as(EP/'_internal/source_map.json',maps)
    write_as(EP/'storyboard/storyboard.json',sb)
    write_as(EP/'audio_preview.json',read(HERE/'rehearsal.json'))
    write_as(P/'audio_preview.json',review)
    print('Saved',len(review['items']),'shots with',len(FRAMES['media']),'images and',len(review['cues']),'cues')
    print([(sc['id'],sc['total']) for sc in sb['scenes']])
if __name__=='__main__':main()
