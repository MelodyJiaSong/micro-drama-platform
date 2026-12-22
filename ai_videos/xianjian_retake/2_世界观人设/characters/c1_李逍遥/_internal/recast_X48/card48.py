from common48 import *
from tools.character_sheet import compose
from PIL import Image
role=li.name
homepage='http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake'
profile='二十二岁，笑起来先扬眉，眼睛跟着弯起来，嘴角有浅梨涡。挺鼻梁，清亮杏眼，下颌自然收窄。身形高挑，肩背结实舒展，腰窄，起身和转身都利落。'
look='黑发高束，额前几绺碎发，马尾根系米白窄布带。米色粗麻毛边交领短衫，露一线赭棕里领和白色内袖。黑布护腕，宽黑护腹，腰带系在右前腰，麻衣下摆到膝上。深色窄裤，黑绑腿和软底布靴。'
state='客栈醒来时双肩无巾，腰间无剑。出门前才把白巾搭上自己的右肩。'
evidence='本轮选定 X48。五官和肩腰比例看选角照，衣层和背面看三视图。游戏头像与行走图用于比对白发带、护腹和衣领。遇险、担忧或低头时保留当时的神态，笑容只在有戏时出现。'
def put(a,b):
 if a!=b:promote(a,b)
def prep(times):
 stage=work/'views';stage.mkdir(exist_ok=True)
 for key,sec in zip(['front','side','back'],times):
  f=stage/f'{role}_{key}.png'
  if sec=='photo':put(portrait,f)
  else:ff('-ss',str(sec),'-i',video,'-frames:v','1',f)
 out=compose(stage,role)
 save(work/'angles.json',dict(source=sha(video),seconds=list(times),sheet=out))
 ff('-i',stage/(role+'_views.png'),'-vf','scale=975:-2','-q:v',2,work/'angles.jpg')
def audition_sound():
 f=work/(role+'_X48.mp3')
 ff('-i',video,'-map','0:a:0','-vn','-c:a','libmp3lame','-b:a','192k',f)
 return f
def public():
 assert read(work/'angles.json')['source']==sha(video)
 assert read(work/'job.json')['sha']==sha(video) and sha(src)=='6e88e009faef0214161041c24a75430355efa3677afc8af2b1e11080cf845e31'
 assert sha(li/'views'/f'{role}_audio.mp3')==read(prior)['voice_samples']['1']['sha256']
 book=read(cc);c=card(book);links=read(nav);prev=c['audition'];st=probe(video)
 clip=next(s for s in st if s['codec_type']=='video');duration=round(float(clip['duration']),2)
 assert 6.8<duration<7.3 and abs(clip['width']/clip['height']-9/16)<.01
 for path in [cc,nav,li/f'{role}.md',show/'README.md',ep/'README.md']:backup(path)
 put(portrait,li/f'{role}.png')
 for k in ['front','side','back','views']:put(work/'views'/f'{role}_{k}.png',li/'views'/f'{role}_{k}.png')
 assert compose(li/'views',role)['status']=='current'
 put(video,li/f'{role}_turntable.mp4')
 audio=audition_sound()
 links['casting']['c1']['label']='李逍遥 · 已选 X48 · 查看选角照'
 c.update(summary=profile+look+state,evidence=evidence)
 c['images']=[{'label':'X48 · 正面、侧面、背面','path':rel(li/'views'/(role+'_views.png'))},{'label':'X48 · 选角原照','path':rel(src)},{'label':'X48 · 全身定妆','path':rel(li/(role+'.png'))}]+[dict(label=lab,path=rel(li/'views'/f'{role}_{k}.png'))for k,lab in zip(['front','side','back'],['正面','侧面','背面'])]
 c['audition']=dict(label='X48 · 客栈伙计试镜',path=rel(video),seconds=round(duration),text=prev['text'],model='seedance2.5',sha256=sha(video))
 c['audio']=[dict(label='X48 · 本次试镜原声',path=rel(audio),text=prev['text']),dict(label='沿用的声音参考',path=rel(li/'views'/(role+'_audio.mp3')),text=prev['text'])]
 txt(li/(role+'.md'),f"""# 李逍遥 · 余杭客栈伙计

[人物卡]({homepage}&deck=cast&id=c1)　[选角原照](../_internal/casting/G001/v6/X48.png)　[全身定妆]({role}.png)　[正侧背](views/{role}_views.png)　[7 秒试镜]({role}_turntable.mp4)　[逐镜故事板]({homepage}&deck=board)

## 定妆 X48

{profile}

{look}{state}

{evidence}

## 试镜

“{prev['text']}”

冲婶婶开个玩笑，话说完才转身。先看他接话时眉眼的变化，再看侧面对肩背和腰线的交代，最后看背面的马尾、布带与衣摆。

[本条原声](_internal/recast_X48/{audio.name})　[对白沿用的声样](views/{role}_audio.mp3)

## Shot prompt 外观

```text
{profile}{look}
```
""")
 for file in [show/'README.md',ep/'README.md']:
  before=file.read_text(encoding='utf8')
  after=before.replace('保留初选 X28、S33 的服装，三视图按实机校正','当前选角分别为 X48 和 S33，三视图按实机校正').replace('转身试镜保留初选 X28、S33 的原服装，重拍正侧背按游戏校正','李逍遥已换为 X48，李大娘沿用 S33，游戏造型对照见人物卡').replace('X28 · 6 秒','X48 · 7 秒').replace('X28 · 9∶16 · 6 秒','X48 · 9∶16 · 7 秒').replace('c1-1_X28/c1-1_X28_turntable.mp4','_internal/recast_X48/c1_X48_turntable.mp4')
  if before!=after:txt(file,after)
 for casting_index in [src.parents[1]/'index.json',src.parent/'_internal/index.json']:
  casting=read(casting_index)
  actor=next(r for r in casting['roles']if r['character']==role)
  assert any(t['code']=='X48'and t['sha256']==sha(src) for t in actor['options'])
  backup(casting_index)
  actor['caption']='已选 X48 · 梨花笑眼 · X46–X55 阳光少年组选角'
  save(casting_index,casting)
 save(cc,book);save(nav,links)
 save(work/'decision.json',dict(adopted=ts(),choice='X48',user='选择X48吧，重出人物卡，视频，还有故事版相关的图片',reference=sha(src),costume=sha(portrait),voice=sha(li/'views'/f'{role}_audio.mp3'),video=sha(video),sheet=sha(li/'views'/f'{role}_views.png'),script=prev['text']))
 put(work/'decision.json',src.parents[1]/'selected/X48/selection.json')
 print(ts(),duration,clip['width'],clip['height'],sha(video)[:10])
if __name__=='__main__':public()

