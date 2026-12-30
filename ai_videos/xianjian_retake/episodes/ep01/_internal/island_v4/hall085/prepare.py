"""Assemble one continuous S2 performance from the existing audio and camera rehearsal."""
from pathlib import Path
from hashlib import file_digest
import copy
import json
import subprocess
import wave

from PIL import Image
from tools.visual_usage import VisualUsage

B = Path(__file__).resolve().parent.relative_to(Path.cwd())
E = B.parents[2]
P = E / 'previews'
O = P / 'ep01_hall082_cut'
T = P / 'ep01_hall085'
F = P / 'ep01_hall085_story'
G = 'HallReturn01'
R = T / '_internal'
U = R / G / 'upload'
S = E / '_internal/scene_shots/c7192064a751/s2.json'
for directory in (U,F):
    directory.mkdir(parents=True,exist_ok=True)

def sha(path):
    with Path(path).open('rb') as f:
        return file_digest(f,'sha256').hexdigest()

def read(path):
    return json.loads(Path(path).read_bytes())

def save(path,data):
    content=(json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
    if path.exists() and path.read_bytes()==content:
        return
    tmp=path.with_suffix('.tmp')
    tmp.write_bytes(content)
    tmp.replace(path)

def nav(label,p,v,extra=''):
    return dict(label=label,href=f'/episode-preview?path={p.as_posix()}&v={v[:12]}{extra}')

original=read(O/'preview.json')
screen=read(O/'audio_preview.json')
staged=read(B/'rehearsal.json')
takes=read(S)['takes']
assert original['sha256']==sha(original['video'])=='c7192064a751581a0d53e942f497059b552eaaba2053b5a7aeb3674a7fbec0ab'
assert screen['sha256']==sha(screen['audio']) and screen['sha256'].startswith('943f616909a1')
first,cut=staged['range']
assert first==3855 and cut==4283
frames=staged['frames']
# Use the exact frames bordering the proposed insertion. These stay on the review side.
before=B/'source'/f'frame{first-1}.png'
after=B/'source'/f'frame{cut}.png'
for number,target in ((first-1,before),(cut,after)):
    still=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-ss',str(number/24),'-i',original['video'],
                                   '-map','0:v:0','-frames:v','1','-c:v','png','-pix_fmt','rgb24','-f','image2pipe','-'])
    assert still.startswith(b'\x89PNG')
    if not target.exists() or target.read_bytes()!=still:target.write_bytes(still)
audio=R/'original-dialogue.wav'
# The excerpt uses the existing mix down to the sample. No new voices or score.
pcm=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',screen['audio'],'-map','0:a:0','-c:a','pcm_s16le','-f','s16le','-'])
assert len(pcm)==8295*2000*4
if not audio.exists() or sha(audio)!='bc9822f03628cca109ed80bfeb1be8a81c8635907d78a63f3a49c27049ff2cb2':
    with wave.open(str(audio),'wb') as out:
        out.setparams((2,2,48000,0,'NONE','not compressed'))
        out.writeframes(pcm[first*8000:(first+frames)*8000])
with wave.open(str(audio),'rb') as wav:
    assert wav.getnframes()==864000 and wav.readframes(864000)==pcm[first*8000:(first+frames)*8000]
audio_sha=sha(audio)
del pcm

files=[]
origins={}
counter={'image':0,'audio':0}
labels={'image':'图片','audio':'音频'}
def bind(path,kind,name,role,purpose=None):
    path=Path(path)
    counter[kind]+=1
    tag=f'@{labels[kind]}{counter[kind]}'
    dest=U/f'{len(files)+1:02}_{kind}{counter[kind]}{path.suffix}'
    if not dest.exists() or sha(dest)!=sha(path):
        dest.write_bytes(path.read_bytes())
    origins[tag]=dict(path=path.as_posix(),sha256=sha(path),purpose=purpose)
    entry=dict(tag=tag,kind=kind,name=name,role=role,path=dest.as_posix(),sha256=sha(dest),bytes=dest.stat().st_size)
    if kind=='image':
        with Image.open(dest) as image:
            entry.update(width=image.width,height=image.height)
        entry.update(referenceUse='generation-reference',purpose=purpose)
    files.append(entry)
    return entry
refs=takes['5c37f3c8']['refs']
def old(index,name,role,purpose=None):
    item=refs[index]
    assert sha(item['path'])==item['sha']
    return bind(item['path'],item['kind'],name,role,purpose)

plate=bind(B.parent/'hall077/open.png','image','东廊 · 内门打开时','场景主图 · 仅定建筑与门位。图中内门已打开。起幅须用闭合的红木格门挡住暗口，临进房才推开。双环近门不动。','plate')
pair=bind(B/'source/pair.png','image','起幅 · 掌柜离开后','G3 原片第 388 帧。只取站位、手位、衣着、晨光和关门状态。走廊透视按首图。','continuity')
old(0,'李逍遥 · 麻衣','浅褐短衫，深色护腕和腰封，白巾另见道具图。','identity')
old(1,'李逍遥 · 脸','只取五官和发束，不改衣着、景别或背景。','identity')
old(2,'黑衣首领','深色包头、黑衣暗红袖口、靛蓝下摆、黑靴。','identity')
old(4,'店巾','按起幅图中白巾的实际位置，搭在侧身时靠镜头的那一肩，前后各垂一端。','prop')
old(5,'赏钱','唯一一只棕布钱袋，袋口用红绳扎住。','prop')
maps={}
for n in range(12,18):
    maps[n]=bind(B/'layout'/f'st{n}.png','image',f'ST{n} · {staged["positions"][str(n)]/24:.2f} 秒','位置图 · 只取人物与钱袋相对位置、内门进深和遮挡次序。','layout')
old(6,'首领声样','仅取黑衣首领说话的音色。')
old(7,'逍遥声样','仅取伙计说话的音色。')
bounds=[0,96,143,235,276,378,432]
lines=[
    ('不许上楼','首领「没有我的吩咐，谁也不许上楼。听明白了？」','逍遥靠画左栏杆面向右，首领在画右面向左，两扇门都关着。','逍遥刚问完话，收着笑等回音。首领微微压低下巴，盯住他，低声立规矩。'),
    ('答应','逍遥「明白！这还不容易？」','两人站在原处，首领和逍遥之间留出递钱的空隙。','逍遥点头答得快，笑得有些轻巧。首领这才伸右手进怀里。'),
    ('拿出赏钱','首领「拿着。这几天，照我说的办，」','首领右手提着袋口从怀中取出钱袋，在胸前略停，向画面中央递。','逍遥看见袋子，笑容一顿，视线跟着红绳落下，张开两手来接。首领仍看着他。'),
    ('钱落掌心','首领「少不了你的赏钱。」','逍遥双掌从下方托住袋身，袋口朝上。','钱袋压得他手腕稍沉。等他托稳，首领才松开袋口，收回右手。逍遥捧袋到胸前。'),
    ('道谢与转身','逍遥「多谢大爷！保管让您宾至如归！」','逍遥捧袋留在画左，首领还在原地看着他。','逍遥先看钱再抬眼，12.65秒笑着道谢，躬身。首领听到道谢才转身，顺廊走过紧闭的近门，衣摆随步子轻摆。到粗木柱后，右手把第二间客房的格门向房内推开。'),
    ('跨过内门','内门合拢，逍遥低头看钱。','首领在第二道门向画右转，跨过门槛，身体依次被这道门柱遮住。逍遥始终在廊上。','首领后脚跟过槛，人在房里才把门合上。逍遥直起身，左手托着袋底，右手捏住袋沿。门响一落，他低头松开红绳，袋口已拉开一指宽，右手仍捏着袋口，笑着往里看。')
]
prefix="""真人古装电影，余杭客栈二楼，清晨。18秒固定双人中景，一条连续表演，以下是同一画面内的时间节拍。全程同机位、同焦距、正常速度，不切镜。@图片1只定建筑、机位与门的位置，图中是末段内门敞开的状态。天井木栏和楼梯在左，廊尾白瓶不动，红木格门列在右侧。离镜头最近、双门环清楚的房门始终紧闭。隔一根粗木柱往里才是随从进入的第二间。起幅按@图片2摆好两人，把@图片1粗木柱左侧的暗口用闭合的红木格门完全挡住，门槛前是连续木地板。一直到15.1秒首领推开这扇格门，才看见同一处门洞。人进去后关回原样。
廊上始终只有两人。李逍遥按@图片3和@图片4，用@音频2的声线。白店巾@图片6沿用@图片2的搭法，逍遥侧身向画右时，白巾横过靠镜头的肩头，一端垂在胸前，一端垂在背后。捧钱、躬身、直起时都不换肩。黑衣首领按@图片5，用@音频1的声线。一只红绳棕布钱袋@图片7。位置图只取人与物的位置、进深和遮挡，浅色为逍遥，深色为首领，中灰小圆为钱袋。人物按真人演，保持体型，脚踏实地走远。"""
suffix="""对白逐句说一次，听者不开口。0.55秒首领「没有我的吩咐，谁也不许上楼。听明白了？」4.1秒逍遥「明白！这还不容易？」6秒首领「拿着。这几天，照我说的办，少不了你的赏钱。」12.65秒逍遥「多谢大爷！保管让您宾至如归！」15.1秒内门打开，17.2秒内门合上。保留脚步、衣料和木门声。画面无文字、字幕、水印或图示，不加配乐。"""
def still_for_review(original):
    # Losslessly compress the large rehearsal stills for the browser. Keep source pixels intact.
    target=R/'stills'/(original.stem+'.webp')
    target.parent.mkdir(exist_ok=True)
    with Image.open(original) as image:
        source_pixels=image.convert('RGB').tobytes()
    if target.exists():
        with Image.open(target) as copy_on_disk:
            if copy_on_disk.convert('RGB').tobytes()==source_pixels:
                return target
    data=subprocess.check_output(['ffmpeg','-v','error','-nostdin','-i',str(original),'-pix_fmt','bgra','-c:v','libwebp',
                                  '-lossless','1','-compression_level','3','-f','webp','-'])
    temp=target.with_suffix('.tmp')
    temp.write_bytes(data)
    with Image.open(temp) as result:
        assert result.convert('RGB').tobytes()==source_pixels
    temp.replace(target)
    return target

items=[]
shots=[]
for n,(title,sub,pos,action) in enumerate(lines,12):
    start,end=[x/24 for x in bounds[n-12:n-10]]
    key=f's2_st{n}'
    tag=maps[n]['tag']
    statement=f'{start:.2f}–{end:.2f}秒，{tag}。{pos}{action}'
    changes={}
    if n==17:
        changes={'首领':'跨过门槛'}
    support={'逍遥':'东廊地面','首领':'客房地面' if n==17 else '东廊地面'}
    stage=dict(key=key,view=tag,positions=pos,contacts=support,changes=changes)
    items.append(dict(key=key,chapter='s2',shot=f'st{n}',title=f'ST{n} · {title}',t=start,end=end,
                      photoAt=staged['positions'][str(n)]/24,flag='pending',detail=action,note=pos,
                      image=maps[n]['path'],badge='连续表演 · 无切镜',subtitle=sub if n<17 else '',
                      frames=[]))
    shots.append(dict(item=n-11,text=statement,staging=stage))
layout=B/'east.blend'
layout_sha=sha(layout)
master=dict(tag=plate['tag'],view='East.077',views={'East.077':plate['sha256']},layoutSha256=layout_sha,
            anchors=['天井木栏','左后楼梯','廊尾白瓶','近门双环','分隔木柱','内门两侧门柱'])
space=dict(place='余杭客栈二楼东廊',layout=layout.as_posix(),sha256=layout_sha,mode='image',purpose='positions-only',master=master)
prompt='\n'.join([prefix,*(s['text'] for s in shots),suffix])
promptfile=U.parent/'prompt.txt'
promptfile.write_bytes(prompt.encode())
group=dict(id=G,title='交代规矩、给赏钱、走进内门',seconds=18,inputs=files,space=space,prefix=prefix,suffix=suffix,shots=shots,promptPath=promptfile.as_posix(),promptSha256=sha(promptfile))
seedance=dict(cutSha256=audio_sha,model='Seedance 2.5',format='16:9 · 720p · 18 秒 · 单条连续中景',groups=[group])
nav82=nav('082 原试剪',O,original['sha256'],'&scene=s2&shot=st12')
review=dict(label='S2 复盘',href='/video-review/scenes/xianjian_retake/ep01/s2')
full=copy.deepcopy(screen)
full.update(kind='storyboard',title='第 1 集 · 三更之约 · 085 补拍方案',tagline='沿用 082 整集原声。只有 S2 交钱与进门段改为走位分镜，未生成真人新片。',version=F.name)
for i in full['items']:
    if i['shot']=='s2_st11':
        i['frames']=[dict(t=i['t'],image=i['image']),dict(t=(first-13)/24,image=before.as_posix())]
        i['end']=first/24
        assert i['t']<=i['photoAt']<i['end']
    if i['shot'] not in {it['key'] for it in items}:continue
    beat=next(r for r in items if r['key']==i['shot'])
    original_still=i['image']
    original_time=i['photoAt']
    i.update(t=first/24+beat['t'],title=beat['title'],note=beat['note'],detail=beat['detail'],badge='085 · 走位分镜',photoAt=first/24+beat['photoAt'])
    if beat['shot']!='st17':
        i['end']=first/24+beat['end']
    else:
        i['detail']+=' 后接原近景，逍遥看到铜钱。'
    if beat['shot']=='st12':i['subtitle']=beat['subtitle']
    i['frames']=[]
    for t in staged['story']:
        if not beat['t']<=t/24<beat['end']:continue
        photo=B/'story'/f'{t:03d}.png'
        assert photo.exists()
        photo=still_for_review(photo)
        beat['frames'].append(dict(t=t/24,image=photo.as_posix()))
        if t+first<cut:
            i['frames'].append(dict(t=(t+first)/24,image=photo.as_posix()))
    assert i['frames'][0]['t']==i['t']
    i['image']=i['frames'][0]['image']
    if beat['shot']=='st17':
        i['frames'].append(dict(t=cut/24,image=after.as_posix()))
        i['frames'].append(dict(t=original_time,image=original_still))
    i['referenceUse']='review-only'
full.pop('editVersion',None)
direct=nav('18 秒分镜',T,audio_sha,'&audio=1')
planlink=nav('本条提示词与参考',T,audio_sha,'&audio=1&view=seedance')
full['navigation']=[direct,planlink,nav82,review]
# Caption times are from the retained mix, including the breath before the thanks.
lines_at=[(.54,1.65,'没有我的吩咐，'),(1.72,3.06,'谁也不许上楼。'),(3.12,3.93,'听明白了？'),
          (4.08,5.76,'明白！这还不容易？'),(6.04,6.83,'拿着。'),(7.65,9.70,'这几天，照我说的办，'),
          (9.92,11.46,'少不了你的赏钱。'),(12.64,13.36,'多谢大爷！'),(13.37,14.86,'保管让您宾至如归！')]
def excerpt_cues(offset):
    return [dict(t=round(offset+t,5),end=round(offset+end,5),text=text) for t,end,text in lines_at]
full['cues']=excerpt_cues(first/24)
for i in full['items']:
    if i['shot'].startswith('s2_st') and i['shot'].split('_')[1] in {f'st{k}' for k in range(12,17)}:continue
    # The incoming still already has the outgoing subtitle burnt in.
    end=min(i['end'],(first-13)/24) if i['shot']=='s2_st11' else i['end']
    start=original_time if i['shot']=='s2_st17' else i['t']
    if i.get('subtitle') and start<end:
        full['cues'].append(dict(t=start,end=end,text=i['subtitle']))
full['cues'].sort(key=lambda c:c['t'])
exhibit=dict(kind='storyboard',cues=excerpt_cues(0),title='首领进门 · 18 秒连续中景',tagline='085 走位分镜 · 只看路线和节拍，未出片。原声来自 082。',version=T.name,lang='zh',
             audio=audio.as_posix(),sha256=audio_sha,duration=18,items=items,
             chapters=[dict(id='s2',title='东廊 · 赏钱与入门',t=0)],seedance=seedance,
             navigation=[nav('整集有声分镜',F,full['sha256'],'&audio=1&scene=s2&shot=st12'),nav82,review])
source=T/'audio_preview.json'
usage=VisualUsage(Path.cwd(),source.resolve(),exhibit)
for f in files:
    if f['kind']=='image':
        usage.files[f['path']].update(referenceUse='generation-reference',purpose=f['purpose'])
seedance['visualUsage']=usage.files
save(source,exhibit)
save(F/'audio_preview.json',full)
save(B/'sources.json',dict(inputs=origins,source=dict(audio=screen['audio'],sha256=screen['sha256'],startSample=first*2000,samples=864000),
                      at24fps=[first,cut],unchanged=original['sha256'],staging=sha(B/'rehearsal.json'),
                      earlier=sha(B.parent/'hall084/edit/trial.mp4'),originals={t:takes[t]['videoSha'] for t in ('5c37f3c8','c1026b49','c6fd4331','2c23f21a','9bf4696f','a2adec31')},
                      destination=source.as_posix(),manifest=sha(source),prompt=sha(promptfile),audio=audio_sha,story=sha(F/'audio_preview.json')))
print('counts',len(items),len(files),len(usage.files),'audio',audio_sha[:12],'material',sha(source)[:12])
