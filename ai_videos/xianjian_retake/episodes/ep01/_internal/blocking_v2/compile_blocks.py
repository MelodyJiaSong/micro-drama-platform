from layout import *
from tools import shot_pack as pack,scene_board
import math
from PIL import Image
from copy import deepcopy

def prop(n):
    d=next((ASSETS/'props').glob(f'p{n}_*'))
    return d/(d.name+'.png')
def plate(n):
    file=bg(6 if n==31 else n)
    return file.parent/'views/set_v2.png' if n in (33,88,90) else file
MORNING='余杭清晨。庭院日光从门外照向柜台，浅金高光、低饱和木色，阴影中保留衣褶；保持自然肤色与中性白巾。'
def light(k):
    if k in ['1.1','1.23','1.24']:return '松林冷绿晨光，银剑偏冷白，越过云顶时逆光渐强，入洞后收至紫蓝暗部。'
    if k=='1.25':return '洞中冷紫背光，紫袖遮挡切到卧房窗外的暖光。'
    if k.startswith('1.'):return '清晨右窗斜光；从床脚反拍仍以该窗为光源。旧木暖棕，白衣不泛黄，暗部有层次。'
    return MORNING
def keyid(k):return 'ep1_s'+k.replace('.','_st')
def asset_index():
    index={}
    for sc in read(src/'prompts.json')['content']['scenes']:
        for old in sc['shots']:
            for r in old['refs']:
                if '/characters/' in r['path']:index[r['key'].split('_')[0]+('a' if r['kind']=='audio' else '')]=r
    return index
chars=asset_index()
names={r['key'].split('_')[1]:k for k,r in chars.items() if k.endswith('a')}
p27=prop(27)
props={}
for no,keys in [(1,'1.25 1.2 1.3 1.4 1.5 1.6 1.7 1.8 1.15 1.16 1.17 1.18 4.6 4.7'),(2,'1.6 1.7 1.8 1.12'),(3,'1.5 1.6 1.21'),(4,'1.19 1.20'),(5,'1.22'),(26,'1.23 1.24 1.25')]:
    for k in keys.split():props.setdefault(k,[]).append(no)
for k in shots:
    s,n=map(int,k.split('.'))
    r=props.setdefault(k,[])
    if s>1 and any(a[0]==1 for a in parse(shots[k]['actors'])):r.append(5)
    if (s==2 and 14<=n<=22) or k=='3.2':r.append(6)
    if (s==2 and n>=20) or s==3 or s==5 and n>=5 or s==6 and n<=8:r.append(7)
    if (s==4 and n>=7) or s==5 and n>=3 or s==6 and n<=9:r.append(27)
def camera(k):
    if k in ('5.6','5.7','5.8'):return '侧向双人中景保住交接，另取醉道士侧近景及逍遥反应。'
    if k=='5.9':return '沿壶耳移到壶口，前景最后一滴，焦点转到逍遥脸上。'
    if k=='1.24':return '低位侧跟，双脚与整把剑一起入画；随他升高，拉出山势，再追入洞口。'
    if k=='1.25':return '撞壁跟至跌落，仰拍紫袖拂来，遮挡匹配到卧房。'
    if k=='1.1':return '随影掠地推近，险些擦到他的靴尖。'
    if k=='1.23':return '侧移保持剑的来处、去路和回旋方向。'
    if k in ['2.1','2.2','4.1','4.5','5.3','6.8']:return '跟随动线把人物送进空间，交代下一处入口。'
    if k in ['1.5','1.19','1.21','2.15','2.17','4.8','4.9','6.9']:return '随视线落到手边细节，保留物件与环境的接触。'
    if k in ['3.3','3.4','3.6','3.8','6.1','6.3','6.5']:return '从逍遥身侧略俯，近景保留门柱和曲起的膝盖。'
    return ['过肩中近景，看对方接住这句话。','双人中景，动作留在画面里。','同轴侧近景，留出视线空间。'][int(k.split('.')[1])%3]
def blocking(k):
    s,n=map(int,k.split('.'))
    if s==3 or s==5 and n>=5 or s==6 and n<=6 or s==2 and n>=20:
        return '逍遥在左，醉道士始终倚坐画右门柱下，右膝曲起，褐葫芦留在腰间。看向对方时一低一高。'
    if k=='6.7':return '逍遥回头，道士才从右柱旁收腿起身，穿过门洞走入庭院。'
    if s==6:return '从堂内沿同一门轴看向柳树，空白瓷壶留在右门槛内。'
    if s==1 and n in (1,23,24,25):return '飞行向右，红柄在后，剑尖在前，只有一柄剑；入洞卡住后人剑分离。'
    if s==1:return '窗在床右。逍遥靠床，婶婶站通道侧。木剑贴床头，锅铲在婶婶手里。'
    if s==2:return '首领在二楼客房门边，随从依次入房；柜台在堂门右侧，楼梯在另一侧。'
    return '客房桌在床前，青衣靠左、蓝巾靠右。后厨托盘带烧鸡和小菜，收酒不撤菜。'
def ref(f,role,ident):
    return dict(kind='image',path=rel(f),role=role,key=ident)
def compile_one(ids,master,gid):
    prev=ids[0];sc=prev.split('.')[0]
    key='ep1_s'+sc+'_'+gid if master else keyid(prev)
    people=sorted({a[0] for k in ids for f in frames[k] for a in f['actors']} - {20})
    refs=[chars['c'+str(i)] for i in people]
    sets=list(dict.fromkeys(f['background'] for k in ids for f in frames[k]))
    if 25 in sets and 30 not in sets:sets.append(30)
    for n in sets:
        refs.append(ref(plate(n),'场景净景',bg(6 if n==31 else n).stem))
    for n in sorted({n for k in ids for n in props[k]}):
        refs.append(ref(prop(n),'道具定型',prop(n).stem))
    lines=[dialogs[k] for k in ids if dialogs[k]]
    for speaker in dict.fromkeys(re.split('[（：]',line)[0] for line in lines):
        refs.append(chars[names[speaker]])
    seconds=max(4,math.ceil(windows[ids[-1]][1]-windows[prev][0]-.000001))
    assert seconds<=30
    purpose='主表演。保留完整因果和对手反应，允许自然调整景别，连续动作中不跳时空。' if master else '补拍备选。'+camera(prev)
    action=''.join(shots[k]['action'] for k in ids)
    if master and prev=='5.6':
        action='逍遥递壶前把盖收在左手，怕被婶婶撞见，讲明只能一口。道士接壶，右手握耳仰头喝，竟一口气不停。逍遥察觉不对想拦，已来不及。道士赞过酒才还壶，逍遥接牢后倒转空壶，只落下一滴。让两人的手和壶完整同框，笑点落在等第二滴的停顿上。'
    if prev=='1.25':action+='只见紫袍背影和袖口，不露脸。梦里喊声来自婶婶。'
    continuity=blocking(prev)
    if '5.5' in ids and prev!='5.5':continuity+='到堂门时，'+blocking('5.5')
    if '6.7' in ids:continuity+='听到怕婶婶时才发生变化。'+blocking('6.7')
    if any(27 in props[i] for i in ids):continuity+='仅有一把月白釉梨形细颈单耳壶，环形壶口，无侧嘴。始终用右手提耳，揭盖用左手。'
    if prev in ('6.10','1.20'):continuity+='婶婶只出画外音。'
    audio=('按标记人物说话，声样只取音色，画内说话时嘴型随台词，只说一遍。\n'+'\n'.join(lines)) if lines else '无对白，只有环境与动作声。'
    text='\n'.join([key,f'时长：{seconds}秒','比例：16:9','参考：'+'、'.join('`'+r['key']+'=>@`' for r in refs),
        '真人电影。人物只取身份和衣着，表情、眼神、呼吸跟随处境。环境图只取陈设、空间与材质。道具只取形制、比例和颜色。',purpose,
        '光色基准：'+light(prev),'空间与连续性：'+continuity,'表演：'+action,'声音：'+audio,'不加配乐、文字、字幕或水印。'])
    result=dict(id=key,text=text,refs=refs)
    if master:result.update(shots=[keyid(k) for k in ids],duration=seconds)
    return result
def texts_and_boards():
    global frames,dialogs
    frames=read(work/'frames.json')
    prev=read(BASE/'preview.json')
    film=read(src/'filming.json')
    story=read(src/'storyboard/storyboard.json')
    compiled=read(src/'prompts.json')
    dialogs={short('ep1_'+s['id']+'_'+st['id']):st.get('dialogue','') for s in film['content']['scenes'][:6] for st in s['shots']}
    prompts=[];items=[]
    for i,(scene,card,blocks) in enumerate(zip(film['content']['scenes'][:6],story['scenes'][:6],groups),1):
        sid=f's{i}';scene['groups']=[]
        singles=[];masters=[]
        for j,members in enumerate(blocks,1):
            gid=f'g{j}'
            ids=[f'{i}.{m}' for m in members]
            scene['groups'].append(dict(id=gid,shots=['st'+str(m) for m in members]))
            block=compile_one(ids,True,gid)
            masters.append(block)
            board=ep/'scenes'/sid/'groups'/gid/'board.png'
            board.parent.mkdir(parents=True,exist_ok=True)
            if len(ids)==1:shutil.copyfile(root/frames[ids[0]][0]['image'],board)
            else:
                cols,rows=scene_board.grid(len(ids))
                canvas=Image.new('RGB',(cols*640,rows*360),'#131718')
                for q,k in enumerate(ids):
                    with Image.open(root/frames[k][0]['image']) as pic:
                        canvas.paste(pic.resize((640,360)),(q%cols*640,q//cols*360))
                canvas.save(board)
        for shot,meta in zip(scene['shots'],card['shots']):
            st=shot['id'];k=f'{i}.'+st[2:]
            assert st==meta['id']
            single=compile_one([k],False,None)
            singles.append(single)
            x,y=windows[k]
            d=shots[k];fr=frames[k]
            angle=camera(k)
            actorids=sorted({str(40 if u[0]==20 else u[0]) for f in fr for u in f['actors']})
            action=d['action']
            stage=blocking(k)
            base=dict(action=action,point=d['title'],camera=angle,lighting=light(k),beats=action,blocking=stage,
                      background='bg'+str(d['plate']),cast=['c'+n for n in actorids],props=['p'+str(n) for n in props[k]],duration=round(y-x,6))
            shot.update(base)
            img=root/fr[0]['image']
            for f in fr:
                (root/f['image']).with_name(Path(f['image']).stem+'_prompt.txt').write_text('导演调度示意，禁止上传。'+f['beat']+'\n'+angle+'\n'+action+'\n'+stage+'\n'+light(k),encoding='utf8')
            href='/episode-preview?path='+rel(NEXT)+'&audio=1&scene='+sid+'&shot='+st
            meta.update(base,adaptation=d['title'],handleDuration=math.ceil(y-x),
                        image=dict(path=rel(img),mtime=int(img.stat().st_mtime*1000)),framePrompt=rel(img.with_name(img.stem+'_prompt.txt')),
                        inserts=[dict(path=f['image'],at=round(f['t']-x,4),label=f['beat'] or str(round(f['t']-x,1))+' 秒') for f in fr[1:]],
                        sourceLinks=[l for l in meta.get('sourceLinks',[]) if not l['url'].startswith('/episode-preview')]+[dict(label='播放本镜',url=href)],
                        packPrompt=rel(pack.shot_dir(ep,sid,keyid(k))/'资料包/prompt.txt'))
            items.append(dict(t=x,end=y,title=st+' · '+d['title'],chapter=sid,shot=st,detail=angle,subtitle=dialogs[k],
                               note=action,image=fr[0]['image'],frames=fr,flag='pending'))
        card['total']=sum(x['duration'] for x in card['shots'])
        prompts.append(dict(id=sid,source=pack.scene_revision(scene,film['source_revision']),shots=singles,groups=masters))
    film['approved_revision']=None
    compiled['content']['scenes']=prompts
    compiled['source_revision']=pack.fingerprint({'content':film['content'],'source_revision':film['source_revision']})
    compiled['approved_revision']=None
    story['version']='ep01_blocking_v2'
    preview=dict(kind='storyboard',eyebrow='仙剑奇侠传  /  EP01',title='三更之约',lang='zh',tagline='调度版 v2 · 蓝 李逍遥　金 李大娘　灰 酒剑仙　紫 首领　青绿 随从 · 审片用',
        audio=rel(BASE/'_internal/mix.wav'),duration=items[-1]['end'],chapters=prev['chapters'],items=items,cues=list(cues()),
        notes=[dict(title='导演审阅版',items=['彩色人偶仅演示构图和走位。人物表演与机位交给主表演段，特写单独备拍。','原版对白、游戏音乐及配乐沿用。待看动作、画面交接与剪辑节拍，未重拍真人画面。'])])
    save(NEXT/'audio_preview.json',preview)
    for name,data in [('filming.json',film),('prompts.json',compiled),('storyboard/storyboard.json',story)]:
        save(work/'candidate'/name,data)
    print('prepared',len(items),len(list(cues())),[len(x['groups']) for x in prompts],max(g['duration'] for sc in prompts for g in sc['groups']))
def apply():
    assert (src/'hashes.json').exists()
    names=['filming.json','prompts.json','storyboard/storyboard.json']
    for nm in names:
        if sha(ep/nm) not in [sha(src/nm),sha(work/'candidate'/nm)] and (not (work/'applied.json').exists() or read(work/'applied.json')[nm]!=sha(ep/nm)):
            raise ValueError('外部变动 '+nm)
    if not (work/'applied.json').exists():
        for file,fp in read(src/'hashes.json').items():
            if sha(root/file)!=fp: raise ValueError(file)
    for nm in names:shutil.copyfile(work/'candidate'/nm,ep/nm)
    save(work/'applied.json',{nm:sha(work/'candidate'/nm) for nm in names})
if __name__=='__main__':
    texts_and_boards()
    if '--apply' in sys.argv:apply()

