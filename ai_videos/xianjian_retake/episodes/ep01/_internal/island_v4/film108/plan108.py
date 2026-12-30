from common108 import *
from copy import deepcopy
assert not (W/'ready.json').exists() and not list(W.glob('G*/sent.json'))
d=read(src);pairs=d['seedance']['groups'][:11];items=d['items'][:51]
assert [g['id']for g in pairs]==keys and [s['item'] for g in pairs for s in g['shots']]==list(range(1,52))
assert sha(d['video'])==d['sha256']
seen=set();assets={};v=[]
vo=deepcopy(pairs[1]['inputs'][-1]);assert vo['name']=='少年声线'
for k,g in enumerate(pairs,1):
 root=W/g['id'];out=root/'upload';out.mkdir(exist_ok=True,parents=True)
 assert rd(g['promptPath']).strip()==joined(g).strip() and sha(g['promptPath'])==g['promptSha256']
 g['sourcePrompt']=g['promptPath']
 if k in (9,10):
  a=deepcopy(vo);a['tag']='@音频1';a['role']='少年音色样本，不复述样本里的内容';g['inputs'].append(a)
  g['prefix']+='\n现场同期收音。@音频1 仅参考青年说话的音色，使用同一年轻男声的自然普通话，不照念样本。'
  g['suffix']='延续动作朝向与受力。仅青年当场开口说指定的一句，原声清楚可辨，唇形逐字同步，讲话时嘴部无遮挡。保留换气、叶响和交锋声，环境声给人声让位。无旁白、字幕、水印、配乐。'
  s=g['shots'][0 if k==9 else 2];i=items[s['item']-1]
  old='青年望过去一怔，嘴唇不动。' if k==9 else '风已掠过，青年抬剑下定决心，嘴唇不动。'
  new='青年看清大妖后倒吸气，切到青年三分之二侧面中景，约第1.5秒他错愕地开口脱口而出「不是吧？」眼睛仍盯着对面，说完立刻提剑。' if k==9 else '风柱掠过后风声落下，切青年带剑的侧前方中景。约第4秒，他喘着气抬眼，咬定主意，开口短促喊出「拼了！」随即提剑。'
  assert old in s['text'];s['text']=s['text'].replace(old,new)
  i['note']=i['detail']=s['text'].split('秒）')[-1]
  assert i['subtitle'] in new
 if k>=6:
  g['prefix']=g['prefix'].replace('由你自然完成','全由你自由设计并自然完成')+' 以中全景为主，保留两侧空间。'
  g['suffix']=g['suffix'].replace('持刀手','持剑手')
 if k<=2:g['suffix']='同期录音，真实普通话。声音样本只取音色，勿复述样本。'+g['suffix']
 if k in (1,4):g['prefix']+=' 青年右后胯系小灰麻包，带鞘长兵刃佩在左腰。'
 if k==11:g['suffix']+=' 结尾留出大妖倒稳、叶冠不动和青年站定的画面，到此结束。'
 for a in g['inputs']:
  p=Path(a['path']);assert sha(p)==a['sha256'] and p.stat().st_size==a['bytes']
  fp=out/(a['kind']+a['tag'][-1]+p.suffix);shutil.copyfile(p,fp)
  a['source']=a['path'];a['path']=rel(fp);assert sha(fp)==a['sha256']
  if a['kind']=='image':assets[a['sha256']]=a
  if a['kind']=='video':
   st=probe(fp);assert len(st['streams'])==1 and st['streams'][0]['codec_type']=='video'
   v.append((a['path'],float(st['format']['duration'])))
  assert a['tag'] in joined(g)
 txt=joined(g)
 if k in (9,10):assert not any(t in txt for t in ['嘴唇不动','无人开口','无台词','心声'])
 f=root/'prompt.txt';f.write_bytes(txt.encode());g.update(promptPath=rel(f),promptSha256=sha(f))
 save(root/'manifest.json',g)
 print(g['id'],len(txt),g['seconds'],len(g['inputs']))
assert len(v)==6 and not set(assets).intersection(sha(i['image'])for i in items)
save(W/'plan.json',dict(version='film108.1',review=rel(src),reviewHash=sha(src),items=items,groups=pairs,model='seedance2.5',ratio='16:9',resolution='720p',end=items[-1]['end']))
save(W/'scope.json',dict(directives=['好的出片把，注意不是吧和拼了是台词，我要seedance出生，不要你后期配音，还有提醒seedance肢体细节都有它来发挥。','我们先出片到战斗结束就行了，做好了剪辑好，配好乐给我看'],range='从船到大叶妖落地止。排除战后、赶路、莲池。',groups=keys,hash=sha(W/'plan.json'),episodeListen=sha(I/'listen.json'),approval='此前用户已明确听过并认可本集。两句按用户审看后指令改为同期对白。',maxSubmissionsPerGroup=1))
from PIL import Image, ImageDraw
sheet=Image.new('RGB',(4*320,((len(assets)+3)//4)*212),'#161616')
for j,a in enumerate(assets.values()):
 im=Image.open(a['path']).convert('RGB');im.thumbnail((316,188));x=j%4*320;y=j//4*212;sheet.paste(im,(x+(320-im.width)//2,y));ImageDraw.Draw(sheet).text((x+6,y+190),a['path'].split('/')[-3]+'  '+a['tag'][-1]+'   '+a['sha256'][:7])
sheet.save(W/'assets.jpg',quality=90)
import cv2
sheet=Image.new('RGB',(6*256,6*152),'#161616')
for j,(path,dur) in enumerate(v):
 cap=cv2.VideoCapture(path)
 for n in range(6):
  cap.set(0,1000*(dur-.07)*n/5)
  ok,im=cap.read();assert ok
  sheet.paste(Image.fromarray(cv2.cvtColor(im,cv2.COLOR_BGR2RGB)).resize((256,144)),(256*n,152*j))
 cap.release()
sheet.save(W/'guides.jpg',quality=90)

