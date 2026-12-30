from pathlib import Path
import json,hashlib,sys,copy
sys.path.insert(0,str(Path.cwd()))
from tools.scene_review import Scene
b=Path(__file__).relative_to(Path.cwd()).parent;a=b.parent;e=b.parents[2]
def read(p):return json.loads(p.read_bytes())
def save(p,d):
 tmp=p.with_suffix('.s44tmp');tmp.write_bytes((json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode());tmp.replace(p)
d=read(a/'preview.json');root=e/'_internal/scene_shots';q=root/'series/ep04_s44.json';idx=root/'series.json'
sheet=read(q);index=read(idx)
entry=next(i for i in index['scenes'] if i['id']=='s44' and i['part']=='ep04')
assert sheet['revision']==entry['revision']
if not (b/'original.json').exists():save(b/'original.json',sheet)
sheet.pop('revision')
sheet['media'][a.name]=dict(path=a.as_posix(),title=d['title'],sha=d['sha256'],video=d['video'])
shots=[];materials=[]
for i,g in zip(d['items'],d['seedance']['groups']):
 board=dict(media=a.name,scene='s44',shot=i['shot'],start=i['t'],end=i['end'],image=i['image'])
 ref=[dict(name=r['tag']+' '+r['name'],role=r['role'],path=r['path']) for r in g['inputs'] if r['kind']=='image']
 prompt=Path(g['promptPath']).read_text('utf8')
 shots.append(dict(id=i['shot'],title=i['title'].split(' · ')[-1],detail=i['detail'],subtitle=i['subtitle'],board=board,draft=prompt,references=ref,used=[],other=[],clips=[]))
 materials.append(dict(role='Seedance 2.5 · '+str(g['seconds'])+' 秒 · 720p · 16:9',label=g['id']+' · 拟交原件，未提交',model='Seedance 2.5',spec=str(g['seconds'])+' 秒 · 720p · 16:9',prompt=g['promptPath'],refs=g['inputs']))
v=dict(id='blocking10',title='走位预演 10',shots=shots,adopted=[],reviewed=False,checks=['姥姥从右侧截路，第一问从第二镜起。','灵儿站在逍遥和姥姥之间，反打不越轴。','逍遥行礼时双手完整可见，起身接得上最后的全景。'],backgrounds=[dict(image=materials[0]['refs'][0]['path'],name='前殿 · 拟用场景外观',shots=[i['id'] for i in shots])])
sheet['variants']=[v]+[x for x in sheet['variants'] if x['id']!=v['id']]
entry['revision']=sheet['revision']=hashlib.sha256(json.dumps(sheet,ensure_ascii=False,sort_keys=True).encode()).hexdigest()
assert read(idx)['scenes']==[{**x,'revision':read(q)['revision']} if x is entry else x for x in index['scenes']]
save(q,sheet);save(idx,index)
scene=Scene('xianjian_retake','ep01','s44')
if not scene.rounds:
 issues=[]
 for start,end,uid,title,sol in [(0,2,'entrance','开场原稿既写喝问又写无对白，第一句容易提前。','第一镜只演截路，第二镜才抬手问话。'),(2,6,'defend','正反打需要让观众看清灵儿替谁说话。','保留逍遥在左、灵儿居中、姥姥在右的站位。双人镜交代保护关系后再切近景。'),(6,8,'bow','初版机位里灵儿挡住逍遥双手，求情的动作读不清。','从灵儿身侧拍逍遥，放宽取景。末镜退回高位，接他起身。')]:
  issues.append(dict(id=uid,origin='review',state='edited',problem=title,solution=sol,shots=[i['key'] for i in d['items'][start:end]],materials=materials[start:end],analysis=dict(cause=title,precheck='看同机位三维预演，核对动作、对白起点与前后支撑。',miss='原版只核对分镜静帧，尚未审查正式视频。',prevention='正式拍摄前按镜核对画面方向、台词和声样。',decision=sol,rationale='让观众看清谁拦路、谁求情，保留原有对白次序。',evidence='S44 走位预演 10，前后均为预演，未生成正片。')))
 scene.append(dict(title='EP04 · 走位预演 10 与拍摄参考（未提交）',name='小子，站住',storyboard='ep04_arc_v8',before='ep04_promise09',after=a.name,issues=issues))
print(scene.url,sheet['revision'])

