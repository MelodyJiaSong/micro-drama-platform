from choice import *
import math,shutil,sys
sys.path.insert(0,str(Path.cwd()))
from tools.visual_usage import VisualUsage
groups=[]
data['seedance']=dict(model='Seedance 2.5',format='16:9 · 720p',cutSha256=data['sha256'],groups=groups)
positions={66:'逍遥在红毯左侧，灵儿居中护着他，姥姥从右侧截住去路。',78:'逍遥在毯左，灵儿在毯右，灯台在两人身后。',79:'灵儿守在门右，逍遥已经走到门外左前方。',61:'逍遥沿中间石径从远处向镜头跑来。',60:'逍遥停在栈桥右边，回头看向山上。',59:'张四在右侧操舟，逍遥在左侧护住胸前药瓶。',57:'床在右侧，窗下木桌在左，逍遥在床沿左边。',6:'逍遥靠楼梯，头领在他左前方，两个随从靠近门槛。'}
amb={66:'殿内脚步回响，灯焰轻响',78:'夜虫和衣料窸窣',79:'晨风拂叶',61:'脚步急促，枝叶擦响',60:'近岸浪声',59:'船板轻响，桨叶入水',57:'木板轻响与呼吸声',6:'三更风声，木门响动'}
fix={31:'从上一镜灵儿笑意切至清晨门外，树影先动，两人已隔了一段路。',34:'空门只剩摇曳树影，两人均不入画。',41:'只拍瓷碟里一颗深紫色金纹丹药，瓶口虚焦，不见人物。',44:'时间跳至夜里，婶婶已痊愈，站在床前。逍遥从地上撑起上身。',52:'头领先走到门槛前，侧脸说完最后一句才跨出去，蓝巾在左先跟上，青衣在右慢半拍随行。逍遥留在楼梯旁。'}
for n,i in enumerate(data['items'],1):
 s=stages[str(n)];bg=s['bg'];lay=w/f'set{bg}.blend';gid=i['key'].upper().replace('_','-')
 folder=w/'shoot09'/gid;up=folder/'upload';up.mkdir(exist_ok=True,parents=True)
 refs=[]
 def add(src,role,use):
  dest=up/(f'{len(refs)+1:02}_'+src.name);shutil.copyfile(src,dest)
  tag='@图片'+str(len(refs)+1)
  refs.append(dict(kind='image',name=dest.name,role=role,purpose=use,referenceUse='generation-reference',path=dest.as_posix(),bytes=dest.stat().st_size,sha256=sha(dest),tag=tag))
  return tag
 add(pick(bg),'场景主图 · '+s['title']+'，取建筑和材质，光线随剧情','plate')
 add(mapping(n),'俯视站位图 · 只取机位与人物位置，画外人物不强行入画','layout')
 prefix='写实古装电影，横幅。@图片1 确定'+s['title']+'环境。位置图只取机位、人物位置，不显示图形文字。'
 if n>=44:prefix+='三更，只用暖灯和窗外冷色夜光。'
 for k in s['cast']:
  if n==41:continue
  prefix+=add(person(k),people[k]+' · 五官发式与衣着','identity')+' 是'+people[k]+'。'
 pos=positions[bg]
 if n in [34,41,52]:pos=fix[n]
 if n==43:pos='逍遥从床沿退向左边木桌，用手撑住桌沿，婶婶仍躺在床上。'
 if 44<=n<=48:pos='逍遥在左边地板上坐起，婶婶站在右侧床前俯看他。'
 contacts={people[k]:('床榻' if k=='2' and n<44 else '船板' if bg==59 else '地面') for k in s['cast']}
 changes={'李大娘':'婶婶已经下床站稳。'} if n==44 else {}
 staging=dict(key=i['key'],view='@图片2',positions=pos,contacts=contacts,changes=changes)
 text='按 @图片2 取景。'+pos+''.join(changes.values())+('' if n in (34,41,52) else fix.get(n,i['detail']))+('依次说普通话。'+i['subtitle'] if i['subtitle'] else '没有人说话。')
 suffix='只收指定对白和现场声，'+amb[bg]+'。没有旁白、配乐、字幕或水印，禁止背景音乐。'
 p=folder/'prompt.txt';p.write_bytes(('\n'.join([prefix,text,suffix])).encode())
 master=dict(tag='@图片1',layoutSha256=sha(lay),view='主景',views={'主景':refs[0]['sha256']},anchors=[a[0] for a in s['props']])
 space=dict(place=s['title'],layout=lay.as_posix(),sha256=sha(lay),mode='image',purpose='positions-only',master=master)
 groups.append(dict(id=gid,title=i['title'],seconds=max(4,math.ceil(i['end']-i['t'])),prefix=prefix,suffix=suffix,shots=[dict(item=n,text=text,staging=staging)],space=space,inputs=refs,promptPath=p.as_posix(),promptSha256=sha(p)))
for i,src in zip(data['items'],j['items']):i['frames']=src['frames']
q=o/'preview.json'
u=VisualUsage(Path.cwd(),q,data)
for g,r in u.uploads:u.files[r['path']].update(referenceUse='generation-reference',purpose=r['purpose'])
data['seedance']['visualUsage']=u.files
save(q,data)
print(len(u.files),sum(g['seconds'] for g in groups))

