from pathlib import Path
import json,hashlib,math,re,sys,copy
import cv2,numpy as np
B=Path(__file__).resolve().parent
repo=Path.cwd()
P=B.parents[2]/'previews/ep03_lotus_pass125'
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
Q=repo/'ai_videos/_internal/eval_cases'
def judge(s):
 # A closed set of explicit comparators. Unstated facts are not approvals.
 tests=[]
 side=re.findall(r'(?:在|向)画面([左右])侧',s)
 if '引导' in s and '指向' in s and len(side)==2:tests.append(side[0]==side[1])
 for rule,pattern in [('同一个物件',r'完全收在([^，。\n]+)内'),('物体本色不变',r'主体为([^，。\n]+)'),('视线不变',r'看着([^。，\n]+)')]:
  if rule in s:
   values=re.findall(pattern,s)
   if len(values)==2:tests.append(values[0]==values[1])
 dist=re.search(r'滑行(\d+(?:\.\d+)?)米才停',s)
 gap=re.search(r'前面(\d+(?:\.\d+)?)米处',s)
 if dist and gap and '立刻' in s and '撞上' in s:tests.append(float(dist[1])>=float(gap[1]))
 if '再开口' in s and '转向' in s:
  order=re.search(r'说[“「][^”」]+[”」]([前后])，[^。]+转向',s)
  if order:tests.append(order[1]=='前')
 tokens=re.findall('「(.+?)」',s.partition('\n')[0])
 if len(tokens)==2 and ('先看到' in s or '只有' in s):
  body=s.partition('\n')[2]
  if all(x in body for x in tokens):tests.append(body.index(tokens[0])<body.index(tokens[1]))
 if '约定全部碎裂' in s:
  parts=s.splitlines()[0].split('：')[1].strip('。').split('、')
  tests.append(all(k+'碎裂' in s for k in parts))
 return all(tests) if tests else None
def exercise():
 out={}
 for k in ['accident-logic','object-place','target-side','address-cue','look-target','prop-description','cue-before-reach','effect-before-cause','break-extent']:
  outcomes=[]
  for j in range(2):
   for side in (('before','after') if j==0 else ('after','before')):
    x=read(Q/k/side/'input.json')['text']
    verdict=judge(x)
    assert verdict is (side=='after'),(k,side,verdict)
    outcomes.append(verdict)
  out[k]=outcomes
 return out
def prompt(rows):
 problems=[]
 texts=[r['prefix']+'\n'+r['shots'][0]['text']+'\n'+r['suffix']for r in rows]
 for j,t in enumerate(texts,1):
  if judge(t) is False:problems.append((j,'明确约束冲突'))
  if '回头是岸' in t or '通路自然会出现' in t or '绕回来了' in t:problems.append((j,'旧稿残留'))
  if j>=65 and any('破天锤'in i['name']for i in rows[j-1]['inputs']):problems.append((j,'碎锤复原'))
  if 67<=j<=71:
   if not (('只让西北一块砖闪白光' in t) and '其余三块一直灰暗' in t) or re.search('四(?:块|砖).{0,10}(?:均|同时|全都|一起|带淡|已有).{0,7}(?:光|亮)',t):problems.append((j,'闪光范围'))
  if 67<=j<=70 and ('尚未触发' not in t or '水面无桥' not in t):problems.append((j,'提前出现通路'))
  if '按画面' in t and '朝' in t and judge(t) is False:problems.append((j,'方向'))
  if '「' in rows[j-1]['shots'][0]['text'] and not re.search('刻着[^。]*「',t) and not any(x['kind']=='audio' for x in rows[j-1]['inputs']):problems.append((j,'缺声线'))
 keys=[(30,'掌心'),(31,'右胯布包'),(44,'可不能砸'),(58,'柱顶'),(59,'箱底'),(60,'腰间布包'),(64,'铁质锤首'),(64,'铜箍迸开'),(64,'木柄一并碎'),(65,'碎铁'),(66,'空了'),(69,'跨上青叶'),(70,'后脚离开青叶'),(71,'褪灰消隐'),(72,'第一根灰白石柱'),(73,'第二根')]
 for j,k in keys:
  if k not in texts[j-1]:problems.append((j,k))
 action=rows[70]['shots'][0]['text']
 if '靴底压实西北那块闪白光的砖' not in action or '交点' in action:problems.append((71,'触发位置'))
 if not (0<=action.find('压实')<action.find('才沿缝亮起')<action.find('褐叶褪灰')):problems.append((71,'触发次序'))
 return problems
def check(data):
 rows=data['seedance']['groups']
 assert not prompt(rows),prompt(rows)
 old=read(P.with_name('ep03_lotus_glow122')/'preview.json')['seedance']['groups']
 oldFindings=prompt(old)
 assert any(x[1]=='闪光范围'for x in oldFindings)
 tests=[]
 for j,x,y in [(71,'靴底压实西北那块闪白光的砖','靴底压实四砖交点'),(68,'西北一块砖','四块砖'),(69,'跨上青叶','直接跳上石台'),(71,'压实','尚未接触'),(64,'木柄一并碎','木柄完整'),(31,'右胯布包','左衣袖'),(59,'箱底','观音座下'),(70,'水面无桥','白桥已经出现')]:
  alt=copy.deepcopy(rows);g=alt[j-1];g['prefix']=g['prefix'].replace(x,y);g['shots'][0]['text']=g['shots'][0]['text'].replace(x,y)
  findings=prompt(alt)
  assert any(a==j for a,_ in findings),(j,x)
  tests.append([j,x,y,findings])
 return {'old':oldFindings,'injected':tests,'current':[]}
def compare(t,src):
 samples={v['fr']:v for row in t['shots'] for v in row['samples']}
 def get(f):
  im=src(f)
  z=samples[f];eye=np.array(z['eye']);front=np.array(z['target'])-eye;front/=np.linalg.norm(front)
  right=np.cross(front,[0,0,1]);right/=np.linalg.norm(right);up=np.cross(right,front)
  out=[]
  for x,y in [(-.7,.7),(.7,.7),(-.7,-.7),(.7,-.7)]:
   p=np.array([x,y,.038])-eye
   u,v=np.rint(np.array([480,270])+np.array([p@right,-p@up])*z['lens']*(960/36)/(p@front)).astype(int)
   assert 12<u<948 and 12<v<528,(f,u,v)
   out.append(round(float(np.median(im[v-7:v+7,u-10:u+10,:])),1))
  return out
 levels=np.array([get(i) for i in range(3332,3385)])
 swings=np.ptp(levels,axis=0)
 edges=np.where(np.diff((levels[:,0]>211).astype(int))==1)[0]
 return dict(levels=levels.tolist(),swings=swings.tolist(),rising=edges.tolist(),valid=bool(swings[0]>65 and max(swings[1:])<28 and len(edges)>=2 and 26<=edges[1]-edges[0]<=31))
if __name__=='__main__':
 o={'explicitRules':exercise()}
 print('controls',len(o['explicitRules']))
 if 'controls' in sys.argv:sys.exit()
 o['prompt']=check(read(B/'metadata.json'))
 for tag,F in [('before',B.parent/'lotus_glow122'),('after',B)]:
  c=compare(read(F/'track.json'),lambda i:cv2.imread(str(F/'both'/f'f{i:04}.png'))[:,:960])
  print(tag,c['swings'],c['rising']);o[tag]=c
 assert not o['before']['valid']and o['after']['valid']
 (B/'validation.json').write_text(json.dumps(o,ensure_ascii=False,indent=1),'utf8')
