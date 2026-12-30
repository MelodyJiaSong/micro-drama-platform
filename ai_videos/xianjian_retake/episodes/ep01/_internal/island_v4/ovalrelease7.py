from ovalstory import *
from copy import deepcopy
import sys
sys.path.insert(0,str(R))
from tools.production_checklist import ProductionChecklist
V=U/'wide';F=U/'clay';stage=V/'draft'
def backup(name):
 b=V/name
 b.mkdir(exist_ok=True)
 for f in [U/'index.json',Z/'audio_preview.json',U/'selection.json',U/'scope.json',D/'production_checklist.json',E/'EP03-review.md',U/'viewcheck.json',U/'tested.json',U/'grid.jpg']:
  if not(b/f.name).exists():shutil.copyfile(f,b/f.name)
 return b
def push(q,ix,d,cur,change):
 p=Z/'audio_preview.json'
 assert not(d['allow_submission']or d['motion_refs']or d['video_refs'])and len(ix)==16
 assert all(sha(R/x['image'])==x['sha']for x in ix)
 d['candidates']=[dict(id=x['id'],src=x['image'],sha=x['sha'])for x in ix if x['candidate']]
 assert [r['id']for r in d['candidates']]==['K01','K04','K09','K11','K14']
 assert [a['images'][0]['path']for k in q['items']for a in k['referencePacks']]==[r['src']for r in d['candidates']]
 v=hashlib.sha256((d['motionSha']+''.join(x['sha']for x in ix)+d['archiveSha']).encode()).hexdigest()[:12]
 q['editVersion']=v;d['revision']=change
 main=d['main'].split('&v=')[0]+'&v='+v
 paths={k:main.replace('&audio=1',s)for k,s in [('main','&audio=1'),('motion','&audio=1&view=motion'),('refs','&audio=1&view=references')]}
 file=E/'EP03-review.md';txt=file.read_text('utf8')
 for k,r in paths.items():txt=txt.replace(d[k]if k in d else d['main'].replace('&audio=1','&audio=1&view=references'),r)
 if change=='clay':
  txt=txt.replace('黄衣替身','无色素模').replace('blender_24s.zip','blender_clay_24s.zip')
 if '远景版用白色椭圆'not in txt:txt=txt.replace('椭圆只标人物位置。','远景版用白色椭圆标人物位置，妖怪靠右后方，保留两者之间整段山路。接招时自然缩短距离，不让人隔空挥刀。')
 d.update(paths)
 c=ProductionChecklist();ck=c.load(D)
 own=rel(U/'scope.json')in ck['inputs']and ck['items']['release']['status']=='pending'and ck['inputs'].get(rel(p))==cur
 t=p.with_suffix('.new');wr(t,q);assert sha(p)==cur;t.replace(p)
 d['board']=sha(p);wr(U/'selection.json',d);wr(U/'index.json',ix)
 shutil.copyfile(V/'grid.jpg',U/'grid.jpg')
 file.write_text(txt,encoding='utf8')
 if own and ck==c.load(D):
  scope=rd(U/'scope.json');scope.update(stills=[r['src']for r in d['candidates']],revision=change);wr(U/'scope.json',scope)
  c.bind(D,[rel(z)for z in [U/'scope.json',U/'selection.json',p,*[R/x['src']for x in d['candidates']]]]);c.current(D,c.load(D))
 print(paths,own)
def wide():
 m=Z/'audio_preview.json';cur=sha(m);q=rd(m);d=rd(U/'selection.json')
 assert cur==d['board']and 'revision'not in d
 backup('near')
 ix=rd(V/'index.json');archive=Z/'grove_wide_16.zip'
 with zipfile.ZipFile(archive,'w')as z:
  for k,a in zip(ix,q['items']):
   assert k['id']==a['id'][4:]
   f=Z/('wide_'+k['id']+'.png');shutil.copyfile(R/k['image'],f);k['image']=rel(f);z.write(f,k['id']+'.png')
   a['image']=k['image'];a['note']=k['description'];a['frames'][0]['image']=k['image']
   for pack in a['referencePacks']:
    pack['images'][0].update(path=k['image'],role='远景只提示双方站位和纵深。靠近、接招和撤出自然完成。人物替换椭圆，勿保留标记。')
  z.writestr('README.txt','\n'.join(k['id']+'　'+k['label']+'　'+k['description']for k in ix))
 q['downloads'][0].update(label='下载 16 张远景图',file=archive.name)
 q['eyebrow']='林战重排　/　山道远景'
 q['tagline']='远景版 · 椭圆在左，叶妖从山道右方接近。K01、04、09、11、14 是候选位置图。其余 11 张只供审看。'
 q['notes'][0]['items'].append('画的是接近前和打退后的距离。近身时再接招，刀锋要真正够到对手。')
 push(q,ix,d,cur,'wide')
if __name__=='__main__':wide()
