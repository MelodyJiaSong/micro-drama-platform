from src import *
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.visual_usage import VisualUsage
old=read(p/'ep03_sign141/preview.json')['seedance']['groups'][0]
reg=d/'_internal/reference_use.json';prior=reg.read_bytes();policy=json.loads(prior)
locks='ceb7db9b21ac 19a151b988b8 b3463807df8f f7902bbfbfeb 67bbf3d94503 e9cb4b691147 49dfd1ee1352 5e252149f244 37bdabe42253 b241ca0d1cb1 4afe44c183f5 b186a95eb389 ca038b139de4'.split()
for j,h in enumerate(locks,4):
 digest=sha(w/f'{j:02}.png');assert digest.startswith(h) and digest not in policy['review']
 policy['allowed'].setdefault(digest,['layout'])
if policy!=json.loads(prior):
 assert reg.read_bytes()==prior
 tmp=w/'registered.tmp';dump(tmp,policy);tmp.replace(reg)
exec((b/'retake.py').read_text('utf-8-sig').split('files=[]')[1].split('for row,role')[0])
plates={k:d.parents[1]/f'2_世界观人设/background/xianling/palace_v3/willow/views/island/peach{n}.png' for n,k in enumerate(['花径','石桥','树桩'],1)}
views={k:sha(v) for k,v in plates.items()}
layout=b/'Orchard.blend';lh=sha(layout)
spec=[(t,x['staging']['positions'],x['text'].split(x['staging']['positions'])[1]) for t,x in zip(['桥头收步','仙灵洞天','转向花径'],old['shots'])]
spec += [
('离桥入林','逍遥居中向左，刻石退到右后。','侧跟。他从桥头踏上桃林石径，稍低头避开花枝，右胯麻包跟着脚步轻晃。'),
('摘一枚黄果','人居左，画右低枝垂着一枚金黄的圆果。','中近景。他收步，拇指抵果梗，单手轻拧摘下一枚黄果，枝条弹回。握住果实，手落向袋口。'),
('绕过池角','人处于画面下半部，石径斜向右上，水在右。','高机位跟拍。手已离开袋口，空手沿石径快走，连续跨过两块湿石。'),
('摘一枚鼠儿果','人在画左，右侧细枝上只有一枚小红果。','侧面中景。指尖摘下一枚拇指大的暗红鼠儿果，顺势收向腰包，随即低头看向岸边。'),
('寻草','逍遥沿池畔向左，水面在身后，岸草在脚边。','平移跟拍。脚步变短，目光从池畔扫到近处草丛，屈膝停下。'),
('采止血草','人物蹲在石径边，双手下方是鲜绿窄叶止血草。','低机位近景。一手拨开杂叶，另一手捏住茎根拔起一小丛，叶片和根部随手离地，切在抬手时。'),
('奔向石桥','逍遥从画右跑向左前方，水岸在身后。','迎面退拍。他已经起身，视线越过镜头锁住桥口，空手加快脚步。'),
('逼近桥口','逍遥位于石径中央，石桥在前方，两侧临水。','俯斜跟拍。石径在池间转弯，他越过最后一个弯，直奔两根高石柱之间的入口。'),
('被挡回来','人朝右，桥口两根石柱分列前后。','固定侧机位。他冲到桥口，前脚骤停，胸前空气压出一圈淡青水纹，冲力把上身推回，他向后踏一步站稳。'),
('再看一眼','人停在桥外画左，石柱留在右侧。','接上镜同一机位。水纹散尽，他定睛看一眼空无一物的桥面，收肩转身。'),
('原路折返','人沿石径向左上方折回，桥头退出右侧。','俯拍跟随。他绕开石柱沿原路跑回池畔，双手自然摆动，一路不停。'),
('树桩边停步','人停在画右，左边临水老树桩搭着一件蓝衫。','从背侧跟到树桩边。他看见垂下来的蓝袖，脚步慢下来，略俯身看向桩面，手还未触到衣料。'),
('白花簪','蓝衫从左侧桩面垂下，白花簪斜压在布上，画右仅留手和衣袖边缘。','切近景，焦点由蓝色袖缘的白绣线移向一支白花簪。手在触到衣衫前停住，留住这一拍。')]
groups=[];items=[];idx=0
for j,((key,lo,hi,f),(name,pos,act)) in enumerate(zip(cuts,spec,strict=True),1):
 gid='ST'+key.upper();u=q/'_internal'/gid/'upload';u.mkdir(exist_ok=True,parents=True);files=[]
 for row in old['inputs'][:4]:
  assert sha(row['path'])==row['sha256'];bind(Path(row['path']),row['name'],row['role'],row['purpose'])
 view='石桥' if j<4 or 10<=j<=14 else '树桩' if j>=15 else '花径'
 bind(plates[view],view,'场景主图 · '+view+'晨光、水岸与桃林','plate')
 if j<=3:
  row=old['inputs'][4+j];assert sha(row['path'])==row['sha256'];im=Path(row['path'])
 else:im=w/f'{j:02}.png'
 bind(im,gid+' · '+name,'位置图 · 只取人物与物件相对位置','layout')
 if j==2:bind(Path(old['inputs'][-1]['path']),'李逍遥声样','只取声线','')
 master=dict(tag='@图片5',view=view,views=views,layoutSha256=lh,anchors=['临水老树桩','桃树','湖岸石径','远桥'])
 space=dict(place='仙灵岛桃林',mode='image',purpose='positions-only',layout=layout.as_posix(),sha256=lh,master=master)
 prefix=old['prefix'].split('@图片5')[0]+'@图片5 取'+view+'与湖岸晨光的实景质感。位置图只取位置。'+('@音频1 仅取青年音色。' if j==2 else '')
 suffix=old['suffix'] if j<=3 else '单镜头，真实湿石、皮肤和布纹。保持自然比例，花瓣稀疏。无对白、字幕、配乐或界面图标。'
 if j>=15:suffix+='靛蓝细绢，白色绣边，白花簪横斜搭在衣上。只出现一件衣裳和一支簪。'
 sec=(hi-lo+1)/24;t=idx/24;idx+=hi-lo+1
 alias=key.replace('b','01');sk='s38_st'+alias
 shot=dict(item=j,text=f'0–4秒 @图片6 {pos}{act}主体动作约{sec:.2f}秒，前后留自然余量。',staging=dict(key=sk,view='@图片6',positions=pos,contacts={'逍遥':'桥头石面' if j<4 else '桃林石径'},changes={'逍遥':'从桥头踏上桃林石径'} if j==4 else {}))
 prompt=u.parent/'prompt.txt';prompt.write_bytes('\n'.join([prefix,shot['text'],suffix]).encode())
 group=dict(id=gid,title=gid+' · '+name,seconds=4,prefix=prefix,suffix=suffix,promptPath=prompt.as_posix(),promptSha256=sha(prompt),shots=[shot],inputs=files,space=space)
 groups.append(group);dump(u.parent/'manifest.json',dict(group=group,frames=[lo,hi],pose=f,editSeconds=sec))
 items.append(dict(t=t,end=idx/24,chapter='s38',shot='st'+alias,key=sk,title=name+' · '+gid,note=pos,detail=act,subtitle='仙灵洞天？' if j==2 else '',badge=f'{j:02}/16 · {sec:.2f} 秒',image=(u.parent/'pose.jpg').as_posix(),referenceUse='preview-only'))
for target,media,field in [('preview.json',q/'orchard.mp4','video'),('audio_preview.json',q/'read.wav','audio')]:
 plan=dict(cutSha256=sha(media),model='Seedance 2.5',format='16:9 · 720p · 每镜拟拍 4 秒',groups=groups)
 z=dict(title='桃林遇阻 · 两枚果子',version=3,lang='zh',part='ep03',duration=idx/24,tagline='S38 · Blender 精简版 142 ｜ 黄果、鼠儿果、止血草、桥口遇阻、蓝衫与白花簪',items=items,chapters=[dict(t=0,id='s38',title='仙灵岛桃林')],sha256=sha(media),editVersion=sha(media)[:12],seedance=plan)
 z[field]=media.as_posix()
 if field=='audio':
  for n,x in enumerate(items):x.update(image=groups[n]['inputs'][5]['path'],referenceUse='generation-reference')
  z.update(kind='storyboard',cues=[dict(t=2.54,end=4.54,text='仙灵洞天？')])
 vu=VisualUsage(Path.cwd(),(q/target).resolve(),z)
 for group in groups:
  for f in group['inputs']:
   if f['kind']=='image':vu.files[f['path']].update(referenceUse='generation-reference',purpose=f['purpose'])
 plan['visualUsage']=vu.files;dump(q/target,z);vu.register_previews();VisualUsage(Path.cwd(),(q/target).resolve(),z).check()
 print(target,z['sha256'])
