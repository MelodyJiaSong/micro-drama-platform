from pathlib import Path
import json,hashlib
from PIL import Image
base=Path(__file__).resolve().parent
d=base.parents[1]
w=d/'2_世界观人设'
m=w/'_internal'
def read(p):return json.loads(p.read_text('utf8'))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rel(p):return p.relative_to(d).as_posix()
src=d/'0_research/_internal/射雕英雄传.txt'
lines=['']+src.read_bytes().decode('gb18030').splitlines()
scene={r['key']:r for r in read(m/'scene_qc.json')}
index={r['key']:r for r in read(m/'asset_index.json')}
chap=read(m/'chapters.json')
assert len(chap)==40 and '附录' in lines[chap[-1]['last']+1]
vplan={r['key']:r for r in read(w/'sound/_internal/voice_plan.json')}
land={}
for key,q in scene.items():
 p=d/index[key]['path']/'planning'/(key+'.blend')
 im=d/q['output']
 assert digest(im)==q['image'] and digest(p)==q['model'],key
 with Image.open(im)as check:
  check.load()
  assert check.size==(3200,1800)
 land[key]=dict(name=index[key]['name'],model=rel(p),layoutSha256=q['model'],wide=rel(im),wideSha256=q['image'])
ranges=[];end=0
for ch in chap:
 a,b=ch['first'],ch['last']
 assert a==end+1 and lines[a].strip()==ch['title']
 people=[p for p,r in index.items()if r['kind']=='人物'and r.get('hits',{}).get(str(ch['number']))]
 ranges.append(dict(source=ch['title'],first=a,last=b,sectionBreaks=[i for i in range(a,b+1) if lines[i].strip()=='※※※'],locations=ch['locations'],mentionsOnly=ch['related'],nameHits=people,voiceDesigns={p:vplan[p]['manifest']for p in people if p in vplan and (d/vplan[p]['manifest']).exists()}))
 assert all(k in land for k in ch['locations']+ch['related'])
 end=b
(base/'分集底本核验.json').write_text(json.dumps(dict(novel=digest(src),scope='回目与材料定位，不代表分集或出场。voiceDesigns 为试音计划，不作配音文件使用。',chapters=ranges,sets=land),ensure_ascii=False,indent=2),encoding='utf8')
print(len(ranges),end,len(land))
