from send import *
from axisplan import viewer
import copy,math,re,os
from PIL import Image,ImageDraw
loc=I/'rim/film';loc.mkdir(exist_ok=True,parents=True)
preview=ep/'previews/ep03_grove_boards'
rev='c096ef8baae9'
mf=preview/'_internal'/rev/'references/manifest.json'
board=read(preview/'preview.json');spoken=read(preview/'audio_preview.json')
assert board['editVersion']==rev and len(board['items'])==78
fi=ep/'filming.json';sb=ep/'storyboard/storyboard.json'
auth='用户已审过第三集整集有声版并认可，刚刚针对双视图 c096ef8baae9 明确说“好了ep3 林战开始出视频吧”。仅限从乘船接近、登岸、林战至堤头初见荷阵，按本次分镜生成 16:9 720p；心声后配。'
def sc(d,sid):return next(x for x in d['content']['scenes']if x['id']==sid)
def sceneinfo(key):return shot_take.shot_info(ep,key)[0]
def pack6(k):return shot_pack.shot_dir(ep,k.split('_')[1],k)/shot_pack.PACK
def setup():
 f=loc/'models.json'
 if not f.exists():save(f,invoke('GET /v1/models',dict(purpose='林战新拍，核对视频模型和可用性'),lambda:MediaClient().request('GET','/v1/models',timeout=40)))
 print([x['id'] for x in read(f)['models'] if x['available'] and 'video'in x['id']])
 src=read(mf);print('packs',len(src['packs']))
 if not (loc/'grant.json').exists():
  assert board['sha256']==sha(root/board['video'])==read(I/'rim/approval.json')['video']
  save(loc/'grant.json',dict(authorization=auth,bind={rel(x):sha(x) for x in [fi,pp,sb,ep/'story.json',drama/'production_checklist.json',preview/'preview.json',preview/'audio_preview.json',mf,root/spoken['audio'],root/board['video']]}))
 refs={};hints={'sea':'雾海礁线','dock':'岛边栈桥','air':'林下蕨草','field':'树根空地','start':'山路接石堤','wall':'干堤水线','platform':'堤头浮叶','haze':'荷阵纵深'}
 for j,(n,a)in enumerate(src['assets'].items(),1):
  f=root/a['file'];assert sha(f)==a['sha']
  if n in hints:
   ref=dict(kind='image',role='场景净景',path=rel(f),key=f'bgForest{j}_'+hints[n])
  else:
   srcs=[r for sid in ['s31','s32','s33']for g in sc(read(pp),sid)['groups']for r in g['refs']if r['kind']=='image'and sha(root/r['path'])==a['sha']]
   if srcs:ref=srcs[0]
   else:
    d=loc/'bound';d.mkdir(exist_ok=True)
    if not (d/(n+'.png')).exists():shutil.copy2(f,d/(n+'.png'))
    ref=dict(kind='image',role='定妆或物件',path=rel(d/(n+'.png')),key=dict(actor='c1',face='c1B',sailor='c29').get(n,n)+'_'+a['label'])
  assert sha(root/ref['path'])==a['sha'] and ref['path'].find('资料包')==-1
  refs[n]=ref
  print(n,ref['key'],ref['path'].split('/')[-1])
 for r in sceneinfo('ep1_s31_g2')['refs']:
  if r['kind']=='audio':refs[r['key'].split('_')[0]+'v']=r
 assert len(refs)==17 and 'c1v'in refs and 'c29v'in refs
 save(loc/'refs.json',refs)
 m=Image.new('RGB',(4*322,4*210),'#161820');draw=ImageDraw.Draw(m)
 for j,(key,r)in enumerate(list(refs.items())[:15]):
  p=Image.open(root/r['path']);p.thumbnail((320,190));x=j%4*322;y=j//4*210;m.paste(p,(x,y));draw.text((x+2,y+191),key,fill='white')
 m.save(loc/'assets.jpg',quality=93)
if __name__=='__main__':setup()
