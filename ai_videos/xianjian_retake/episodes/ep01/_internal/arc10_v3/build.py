from stills import *
import hashlib, re, shutil, math, functools, wave
import numpy as np
from PIL import Image
w=here.relative_to(root)
p=ep/'previews'
game=d/'0_research/game_capture/_internal'
scout=game/'_internal/arc10_scout'
navfile=assets/'_internal/review_navigation.json'
musicfile=d/'_internal/music/catalog.json'
def read(f):return json.loads(f.read_text(encoding='utf-8-sig'))
def save(f,x):f.write_text(json.dumps(x,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def board(n):return p/f'ep{n:02}_arc_v3'
def link(n):return '/episode-preview?path='+board(n).as_posix()+'&audio=1'
host='http://127.0.0.1:8766'
names='零 三更之约 我也会去 仙灵岛 既不回头 御剑乘风来 答应我 回家 这回是真的 一支银钗 比武招亲'.split()
turns=['','一杯掺水的酒，换来三更赴约。','逍遥答应去帮别人，回家却听见婶婶病倒。','从求药、破阵一路到相识。丹药已拿到，两个人却还在约下一次见面。','刚刚答应不忘，回到客栈却连灵药都不记得。','赴约学剑，回家第一次用上。救出的姑娘认得他，他却不记得她。','她唯一能投奔的地方，是他家那间客栈。','大娘一掌护住一家人。等孩子真要走了，她把一直收着的旧剑交了出去。','两次呼救，灵儿两次回头。这回她要救的是逍遥。','买钗、借钱、帮人。两个人逛了一天苏州，结交了明天会在擂台边重遇的书生。','他赌的是一笔勾销，她争的是一口气。打赢之后，两个人才第一次认真谈婚事。']
ranges=[None,(1,6),(7,22),(23,43),(44,52),(53,66),(67,73),(74,85),(86,95),(96,109),(110,119)]
def title(n):return f'第 {n} 集 · {names[n]}'
def num(g):return next(n for n in range(1,11) if ranges[n][0]<=g<=ranges[n][1])
def textfile(a):return (w/(a+'.txt')).read_text(encoding='utf8').strip().splitlines()
rows={}
for a in 'a b c d rest plus'.split():
    for r in textfile(a):
        id,keys,cast,desc=r.split('|')
        rows[id]=(keys.split(),desc.split('；'))
beats=[]
for a in ('beats','late','suzhou'):
    for r in textfile(a):
        g,id,label,*line=r.split(' ',3)
        beats.append((int(g),id,label,line[0] if line else ''))
assert sorted(id for g,id,*_ in beats)==sorted(k+str(j) for k in rows if k not in ('places','props') for j in range(1,10))
assert list(dict.fromkeys(b[0] for b in beats))==list(range(48,120))
lookup={id:num(g) for g,id,*_ in beats}
def img(id):
    target=board(lookup[id])/'_internal/frames' if id in lookup else ep/'previews/arc_v3_assets'
    return target/(id+'.png')
def ff(*args):subprocess.run(['ffmpeg','-loglevel','error','-y',*map(str,args)],check=True)
def cuts(k):
    src=stage/(k+'.png')
    a=np.asarray(Image.open(src).convert('RGB'),dtype=np.float32)
    H,W=a.shape[:2]
    xy=[]
    for axis,L in [(1,W),(0,H)]:
        # Detect true panel boundaries on the master. Equal thirds are not guaranteed.
        diff=np.abs(np.diff(a,axis=axis)).mean(axis=2)
        profile=diff.mean(axis=1-axis)+np.percentile(diff,40,axis=1-axis)
        def edge(i):
            center=round(L*i/3)
            j=center-25+int(profile[center-25:center+25].argmax())+1
            return int(j)
        xy.append([0,edge(1),edge(2),L])
    xs,ys=xy
    print(k,W,H,xs,ys,flush=True)
    args=[]
    for i in range(9):
        j,h=i%3,i//3
        dest=img(k+str(i+1))
        dest.parent.mkdir(exist_ok=True,parents=True)
        x0,y0=xs[j]+5,ys[h]+5
        scale=min((xs[j+1]-x0-5)/16,(ys[h+1]-y0-5)/9)
        width,height=int(16*scale),int(9*scale)
        x=(xs[j]+xs[j+1]-width)//2
        y=(ys[h]+ys[h+1]-height)//2
        args+=['-map','0:v:0','-vf',f'crop={width}:{height}:{x}:{y}','-frames:v',1,'-threads',1,dest]
    ff('-i',src,*args)
    return dict(master=src.relative_to(root).as_posix(),sha=sha(src),x=xs,y=ys)
def crop():
    stats={}
    for k in rows:
        if (stage/(k+'.png')).exists():stats[k]=cuts(k)
    save(w/'panels.json',stats)
props='旧铁剑与锈迹 手卷家书 玉镯绣鞋 银钗 糖葫芦 药钱与纸包 麻绳 蜂巢 擂台长剑'.split()
places='郊外榆树 苏州城门 水巷摊位 药铺 酒桌 林家堡 擂台 西厢房 月下花园'.split()
def pack(id,items,label):
    images=[]
    for path,name,role in items:
        assert path.exists(),path
        images.append(dict(tag=f'@图片{len(images)+1}',path=path.as_posix(),role=role,name=name,mtime=int(path.stat().st_mtime*1000)))
    return dict(key='v3_'+id,kind='main',label=label,images=images)
def design(g,id):
    chars,sc,pr={
        48:('1',[],[]),49:('1 29',[],[]),50:('1 2',[],[]),51:('1 2',[],[]),52:('1 3 4',[],[]),
        54:('1',[],[8]),55:('1',[],[8]),58:('1 6',[],[]),59:('1 6',[],[]),60:('1 36',[],[]),61:('1 24',[],[]),63:('1 2',[],[]),65:('1 34',[],[]),66:('1 34 4 5',[],[]),68:('1 34 2 29',[],[]),
        72:('1 34 35',[],[]),73:('1 34 35',[],[]),75:('1 34 3',[],[]),76:('1 34 3',[],[]),77:('1 34 3',[],[8]),78:('1 2 3',[],[]),84:('1 2',[],[1,2,3]),85:('1 2',[],[1,2]),
        100:('1 34',[3],[5]),101:('1 34',[3],[4]),104:('1 34',[3],[6]),105:('1 34',[4],[6]),108:('1 38 34',[5],[]),
        116:('38 39 1',[],[]),117:('1 34 39',[],[]),118:('1 34',[8],[]),119:('1 37',[9],[])
    }.get(g,('1 34 37',[1],[7]) if 88<=g<=95 else ('1 37 39',[7],[9]) if 113<=g<=115 else ('1 38',[6,7],[]) if g in (111,112) else ('1 34',[3],[]) if 96<=g<=110 else ('1 34 2',[],[]) if 79<=g<=83 else ('1',[],[]) if g<65 else ('1 34',[],[]))
    items=[]
    for i in chars.split():
        path=ref(i)
        items.append((path,path.parents[1].name.split('_',1)[1],'人物定妆'))
    for k in rows[id[:-1]][0]:
        if k.isnumeric() or k.startswith('g'):continue
        if k=='tomb' and g in (71,72) or k=='palace' and g==70:continue
        items.append((ref(k),{'tomb':'墓园','palace':'水月宫','landing':'岸边'}.get(k,ref(k).parent.name),'空间参考'))
    items.extend((img('props'+str(i)),props[i-1],'道具设计') for i in pr)
    items.extend((img('places'+str(i)),places[i-1],'场景设计') for i in sc)
    packs=[pack(id,items,'本场资产 · 审看')]
    sources={84:('bag02',[1]),92:('grove02',[3,5,6]),100:('canal02',[3]),101:('canal02',[6,8,12,17,20,25]),111:('ring03',[1,3]),118:('moon02',[1]),119:('moon02',[2])}
    if g in sources:
        run,ns=sources[g]
        packs.append(pack(id+'_PAL98',[(scout/run/f'p{i:02}.png',f'复玩第 {i} 页','实机考据，仅供核对') for i in ns],'实机考据 · 仅核对'))
    return packs
tracks={48:77,49:8,50:36,53:36,54:37,55:36,58:86,60:49,65:34,66:37,67:24,68:70,70:77,71:33,72:75,74:76,75:38,78:30,79:24,82:8,86:8,88:71,90:37,91:71,94:71,95:50,96:50,108:71,110:50,111:14,114:38,115:74,118:51}
def wav(tr):return d/f'_internal/music/original/{tr:03}.wav'
def track(g):return tracks[max(i for i in tracks if i<=g)]
def sound(n,spans):
    out=board(n)/'_internal/review.m4a'
    out.parent.mkdir(parents=True,exist_ok=True)
    if len(spans)==1 and spans[0][1].endswith('.m4a'):return spans[0][1]
    ops=[];inputs=[]
    for j,(length,path) in enumerate(spans):
        orig=path.endswith('.wav')
        inputs+=[*(['-stream_loop','-1'] if orig else []),'-t',length,'-i',path]
        op=f'[{j}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,apad,atrim=end_sample={round(length*48000)},asetpts=N/SR/TB'
        if orig:op+=f',volume={0 if n==6 else -4}dB,afade=t=in:d=0.45,afade=t=out:st={length-.67}:d=0.65'
        ops.append(op+f'[a{j}]')
    ops.append(''.join(f'[a{j}]' for j in range(len(spans)))+f'concat=n={len(spans)}:v=0:a=1[m]')
    ff(*inputs,'-filter_complex',';'.join(ops),'-map','[m]','-c:a','aac','-b:a','192k','-movflags','+faststart',out)
    return out.as_posix()
def assemble(n):
    folder=board(n)
    folder.mkdir(parents=True,exist_ok=True)
    ch=[];items=[];cues=[];spans=[];t=0
    for v in {1:[1],2:[2],3:[3,4,5],4:[6]}.get(n,[]):
        a=read(p/('abyss_review_s1_s6' if v==1 else f'ep0{v}_board_v2')/'audio_preview.json')
        for r in a['chapters']:
            ch.append(dict(id=r['id'],title=re.sub('^第 *[0-9]+ *集 *· *','',r['title']),t=r['t']+t))
        for r in a['items']:
            for f in r.get('frames',[]):f['t']+=t
            items.append(dict(r,t=r['t']+t,end=r['end']+t))
        for r in a['cues']:cues.append(dict(r,t=r['t']+t,end=r['end']+t))
        spans.append([a['duration'],a['audio']]);t+=a['duration']
    for g,id,label,lines in beats:
        if num(g)!=n:continue
        chapter=f's{g}'
        if not ch or ch[-1]['id']!=chapter:
            src=read(game/f'G{g:03}/r01/manifest.json')
            ch.append(dict(id=chapter,title=f"G{g:03} · "+src['items'][0]['title'],t=t))
            i=0
        i+=1
        shot=f'st{i}'
        start=t
        for line in lines.split('/') if lines else []:
            who,body=line.split('：',1)
            dt=max(2.65,.85+len(body)*.219)
            cues.append(dict(t=t+.16,end=t+dt-.04,who=who,text=body,chapter=chapter,shot=shot))
            t+=dt
        t=round(max(t+.36,start+(4.7 if g in (72,73,85,95,119) else 3.75 if lines else 3.1)),4)
        path=img(id).as_posix()
        detail=rows[id[:-1]][1][int(id[-1])-1]
        detail={'d1106':'家丁刚要喊好，同伴已经捂住了嘴。','d1138':'月如垂眼，横在眼前的剑不再往前。','e488':'逍遥给婶婶服下紫金丹，伸手试她额头。','b899':'月如横剑。下一镜，同一棵树下被绑的人换了。','k851':'大娘扶住柜台，目送两个孩子出门。'}.get(id,detail)
        source='/game-capture?drama='+d.as_posix()+f'&scene=G{g:03}&view=items'
        items.append(dict(t=start,end=t,chapter=chapter,shot=shot,title=shot+' · '+label,image=path,frames=[dict(t=start,image=path,referenceUse='review-only')],note=detail,detail=detail,source=source,flag='pending',badge=f'{t-start:.1f} 秒',subtitle=lines.replace('/','　'),referencePacks=design(g,id)))
        music=wav(76 if g==73 and id in ('k734','h739','k735','k736','k737','k738','k739') else track(g)).as_posix()
        if not spans or spans[-1][1]!=music:spans.append([0,music])
        spans[-1][0]+=t-start
    nav=[dict(label=('上一集' if k<n else '下一集')+' · '+names[k],href=link(k))for k in (n-1,n+1) if 1<=k<=10]
    notes=[turns[n]]
    if n==2:notes.append('沿用原听审声轨。S19 第 2–4 镜、S20 第 5 镜暂缺配音。')
    if n>=4:notes.append('G048 起使用游戏原曲与改编字幕。实机出处供核对，画面和节奏均为审看稿。')
    if n==5:notes.append('山神庙授剑仅供构图审看，动作走位待定。')
    manifest=dict(title=title(n),eyebrow='仙剑奇侠传 · 故事板 v3',version=folder.name,lang='zh',part=f'ep{n:02}',kind='storyboard',tagline=turns[n],chapters=ch,items=items,cues=cues,duration=t,audio=sound(n,spans),navigation=nav,notes=[dict(title='分集审看',items=notes)])
    save(folder/'audio_preview.json',manifest)
    save(w/f'ep{n:02}.json',dict(spans=spans,sha=sha(manifest['audio']),manifest=sha(folder/'audio_preview.json')))
    print(n,round(t,2),len(items),len(ch),len(cues),flush=True)
if __name__=='__main__':
    if 'crop' in sys.argv:crop()
    for n in sys.argv[1:]:
        if n.isnumeric():assemble(int(n))
