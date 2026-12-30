"""现场审查工具。审查者自行设置检查点、按键、观察笔记、对照清单和结论。只能存放在各自审查目录。"""
from survey import *
from uuid import UUID
import os,datetime,re
sys.path.insert(0,str(Path.cwd()))
from tools import environment_review as er
def ref(p):return dict(path=p.resolve().relative_to(Path.cwd()).as_posix(),sha256=sha(p))
def create(p,info):
 if p.exists():raise FileExistsError(p)
 dump(p,info)
def get(p):return json.loads(p.read_bytes())
def turn(v,n,rq,rs):
 assert not any(a['turn']==n for a in v['turns'])
 v['turns'].append(dict(turn=n,request=sha(rq),result=sha(rs),time=datetime.datetime.now().astimezone().isoformat()))
def begin(parent,identity,thread,save):
 assert UUID(thread).int
 assert parent.resolve().is_relative_to(root/'review')
 parent.mkdir(exist_ok=True,parents=True)
 ticket=parent/'ticket.json';create(ticket,dict(identity=identity,checkpoint=ref(save),thread=thread,engine=ref(game/'pal_rec.exe')))
 v=dict(identity=identity,thread=thread,independent=True,game=sha(game/'pal_rec.exe'),checkpoint=ref(save),turns=[],routes=[])
 create(parent/'journal.json',v)
def play(parent,keys):
 path=parent/'journal.json';v=get(path);i=len(v['routes'])
 assert i in (0,1) and 'baseline'not in v
 if not all(re.fullmatch('[0-3x]+',z)for z in keys):raise ValueError('每次输入用 0123x 的组合表示，四帧停留由记录器添加')
 p=parent/f'route{i+1}';p.mkdir()
 rq=p/'request.json';create(rq,dict(keys=keys,game=v['game'],checkpoint=v['checkpoint']))
 save=Path(v['checkpoint']['path']).resolve();assert sha(save)==v['checkpoint']['sha256']
 s=Play(save,p);steps=[]
 try:
  for cmd in ['R\nG....']+['G'+k+'....'for k in keys]:
   m,uv=s.act(cmd,True);raw=s.log[-1]
   steps.append(dict(frame=raw['frame'],sha256=raw['sha256'],seq=cmd,map=m,x=raw['xy'][0],y=raw['xy'][1],uv=uv))
   print(raw['frame'],m,uv,flush=True)
 finally:s.close()
 out=p/'walk.json';create(out,steps)
 turn(v,str(i),rq,out)
 v['routes'].append(dict(issuedAt=str(i),reviewedAt=str(i+1),keys=keys,returned=[q['sha256']for q in steps],file=ref(out)))
 dump(path,v)
 print('落点和画面数',len(set((s['map'],s['x'],s['y'])for s in steps)),len(set(s['sha256']for s in steps)))
def baseline(parent):
 path=parent/'journal.json';v=get(path);assert len(v['routes'])==2
 for r in v['routes']:er.check_walk(drama,er.File.model_validate(r['file']))
 assert v['routes'][0]['keys']!=v['routes'][1]['keys']
 q=parent/'observations.md';note=parent/'baseline.md'
 if not(q.exists()and note.exists()):raise ValueError('分别提交两次实机观察与未看工程前的原作基准')
 turn(v,'2',parent/'route2/walk.json',q);turn(v,'3',q,note)
 v['baseline']=sha(note);dump(path,v)
def close(parent):
 path=parent/'journal.json';v=get(path)
 assert sha(parent/'baseline.md')==v['baseline']
 facts=parent/'evidence.txt';report=parent/'report.md';inputs=parent/'seen.json'
 assert facts.exists()and report.exists()and inputs.exists()
 refs=[ref(Path(s))for s in get(inputs)]
 bundle=parent/'bundle.json';create(bundle,[[str(i),r['path']]for i,r in enumerate(refs)])
 turn(v,'4',bundle,facts);turn(v,'5',facts,report);v['report']=sha(report)
 audit=parent/'audit.json';interaction=parent/'interaction.json'
 create(audit,dict(identity=v['identity'],thread=v['thread'],game=v['game'],checkpoint=v['checkpoint']['sha256'],report=sha(report),walks=[r['file']['sha256']for r in v['routes']],bundle=sha(bundle),evidence=sha(facts),inputs=refs))
 create(interaction,v)
 create(parent/'receipt.json',dict(audit=ref(audit),interaction=ref(interaction),report=ref(report),routes=[r['file']for r in v['routes']]))
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('folder');p.add_argument('op',choices=['begin','play','baseline','close']);p.add_argument('args',nargs='*');a=p.parse_args()
 if not re.fullmatch('[0-9A-Za-z_.-]+',a.folder) or a.folder.startswith('.'):raise ValueError(a.folder)
 parent=root/'review'/a.folder
 if a.op=='begin':
  area,t,ch,j=a.args;begin(parent,area,t,source/f's020_s119/ch{ch}/before{j}.rpg')
 elif a.op=='play':play(parent,a.args)
 elif a.op=='baseline':baseline(parent)
 else:close(parent)
