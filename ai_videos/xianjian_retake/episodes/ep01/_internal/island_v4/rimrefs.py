from rimplay import *
from tools import shot_pack
def link(shots,folder):
 sources={'sea':('离岸海面','x4'),'dock':('乌篷船与栈桥','x3'),'air':('林径与蕨草','x1'),'field':('树根与林中空地','x2'),'start':('山路接堤头','z1'),'wall':('堤顶与水线','z2'),'platform':('石砌堤头与巨叶','z3'),'haze':('迷阵纵深','z4')}
 names={'actor':'逍遥造型','face':'逍遥定妆','sailor':'张四造型','c72':'绿叶小妖','c73':'绿叶妖精','p29':'长身佩刀','p30':'灰麻行囊'}
 bank={**{n:(label,frames/(filename+'.png')) for n,(label,filename)in sources.items()},**{n:(label,pins[n])for n,label in names.items()}}
 table={}
 blocked={sha(R/x['image'])for x in shots}
 for n,(label,f)in bank.items():
  assert f.suffix=='.png' and sha(f)not in blocked
  assert ('/frames/'not in f.as_posix() or f.stem[0]in'xz') and 'renders'not in f.parts
  if n in sources:assert rd(frames/(f.stem[0]+'.json'))['rects'][int(f.stem[1])-1]['sha']==sha(f)
  table[n]=dict(file=rel(f),label=label,sha=sha(f))
 def which(k):
  if k[0]=='a':
   return {'a1':'sea dock','a2':'sea dock','a3':'sailor dock sea','a4':'face actor dock sea'}[k]
  if k[0]=='b':return 'dock actor sailor face p30 p29' if k!='b2'else 'dock actor'
  if k in ['d1','d2','d3','d4','p4','e2']:return 'air'
  if k in ['n2','p2','p3','f1']:return 'air c72'
  if k in ['e4','h4']:return 'actor p29 p30 field'
  if k in ['c3','c4','f3','g4','h1','t3']:return 'face actor '+('air' if k.startswith('c')else 'field')
  if k[0] in 'cdepn':return 'air face actor p30 p29'
  if k[0] in 'fghlo':return 'c72 field' if k in ['l1','o1','o2']else 'field actor c72 p29 face p30'
  if k[0] in 'vkw':
   return dict(w1='start face actor p30 p29',v1='start wall',v2='wall platform',w2='wall actor face p29 p30',v3='platform wall',w3='actor p30 p29 platform',w4='platform',k3='face actor haze',v4='haze wall platform')[k]
  if k in ['m1','m2','m3','m4','y1','t4']:return 'field c73'
  if k in ['u3','r2','s2']:return 'p29 c73 field'
  if k in ['j4','i4','t2']:return 'field actor face p29 p30'
  return 'field actor c73 p29 face p30'
 refs={};seen={}
 for shot in shots:
  k=shot['id'];combo=which(k)
  if combo not in seen:
   code=f'pack_{len(seen)+1:02d}'
   loc=folder/'references'/code;tmp=U/'packages'/code;tmp.mkdir(parents=True,exist_ok=True);(tmp/shot_pack.UPLOAD).mkdir(exist_ok=True);loc.mkdir(parents=True,exist_ok=True)
   imgs=[];whitelist=[]
   for j,n in enumerate(combo.split(),1):
    rec=table[n];tag=f'@图片{j}';name=f'{j:02d}_{n}.png'
    if not(tmp/name).exists():shutil.copy2(R/rec['file'],tmp/name)
    assert sha(tmp/name)==rec['sha']
    upload=tmp/shot_pack.upload_copy(tmp,dict(tag=tag,kind='image',file=name))
    dst=loc/upload.name
    if not dst.exists():shutil.copy2(upload,dst)
    assert sha(upload)==sha(dst) and sha(dst)not in blocked
    role=rec['label']+(' · 空景，只定空间'if n in sources else ' · 造型，不指定动作或神态')
    imgs.append(dict(path=rel(dst),tag=tag,role=role,name=rec['label']))
    whitelist.append(dict(tag=tag,asset=n,upload=rel(dst),sha=sha(dst),source=rec['file'],original=rec['sha']))
   refs[code]=dict(assets=whitelist,shots=[])
   seen[combo]=dict(key=code,kind='main',label='拟上传',images=imgs)
  pack=seen[combo];refs[pack['key']]['shots'].append(shot['chapter']+'_'+shot['shot'])
  shot['referencePacks']=[pack]
 assert sum(len(z['shots'])for z in refs.values())==len(shots)
 wr(folder/'references/manifest.json',dict(stage='review only',submitted=False,packs=refs,assets=table,excluded='全部审看画面、前版视频帧、白模与风效演示'))
 print(len(refs),'packs',len(table),'independent assets',flush=True)

