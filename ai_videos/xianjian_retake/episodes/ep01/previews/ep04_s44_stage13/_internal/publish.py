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
v=dict(id='stage13',title='带景走位与表情 13',shots=shots,adopted=[],reviewed=False,checks=['姥姥从右侧截路，第一问从第二镜起。','灵儿站在逍遥和姥姥之间，反打不越轴。','逍遥行礼时双手完整可见，起身接得上最后的全景。'],backgrounds=[dict(image=materials[0]['refs'][0]['path'],name='前殿 · 拟用场景外观',shots=[i['id'] for i in shots])])
v['backgrounds']=[dict(image=m['refs'][0]['path'],name='前殿 · '+i['id'],shots=[i['id']]) for i,m in zip(shots,materials)]
sheet['variants']=[v]+[x for x in sheet['variants'] if x['id']!=v['id']]
entry['revision']=sheet['revision']=hashlib.sha256(json.dumps(sheet,ensure_ascii=False,sort_keys=True).encode()).hexdigest()
assert read(idx)['scenes']==[{**x,'revision':read(q)['revision']} if x is entry else x for x in index['scenes']]
save(q,sheet);save(idx,index)
