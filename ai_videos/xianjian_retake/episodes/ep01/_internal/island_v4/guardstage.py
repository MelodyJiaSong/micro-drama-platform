from guardbase import *
prior=L/'before';prior.mkdir(exist_ok=True)
raw=read(L/'proposal.json')
def conform(v):
 return json.loads(json.dumps(v,ensure_ascii=False).replace('剑路','刀路').replace('剑锋','刀锋'))
doc=conform(raw)
intext=''.join(r['prompt'] for r in raw.values());assert all('剑'not in r['prompt']+r['row']['text'] for r in doc.values())and intext.count('剑路')==4 and intext.count('剑锋')==1
assert '“剑路”统一为“刀路”'in read(L/'check.json')['conclusion']and '“剑锋”改为“刀锋”'in read(L/'check.json')['conclusion']
if __name__=='__main__':save(L/'conform.json',dict(source=sha(L/'proposal.json'),review=sha(L/'check.json'),changes={'剑路':'刀路','剑锋':'刀锋'},new=doc))
def review():
 check=read(L/'check.json');assert check['conclusion'].lstrip('*').startswith('通过'),check
 b=read(L/'brief.json');r=read(L/'dispatch_request.json');e=root/check['evidence']
 assert check['thread']and sha(e)==check['source']and read(e)['question']==r['question']and sha(L/'brief.json')==r['brief'] and r['proposal']==b['source']==sha(L/'proposal.json')
 for f,h in {**b['refs'],**read(e)['refs']}.items():assert sha(root/f)==h
 return check
def stage():
 files=[fi,pp,sb,reg]
 if not(prior/'base.json').exists():
  for f in files+[drama/'production_checklist.json',drama/'production_checklist.md']:shutil.copy2(f,prior/f.name)
  save(prior/'base.json',{rel(f):sha(f)for f in files})
 film,prompt,sboard,pol=[read(prior/f.name)for f in files]
 changed=[];old=[];pc=read(N/'preview.json')
 byid={c['id']:c for c in pc['chapters']}
 for sid in ('s32','s33'):
  fs=sc(film,sid);ps=sc(prompt,sid);bs=next(x for x in sboard['scenes'] if x['id']==sid)
  old.extend(v['id']for v in ps['groups']+ps['shots'])
  for node in [fs,ps,bs]:
   node['shots']=[]
   if 'groups'in node:node['groups']=[]
  purpose='青年在两只小叶妖的夹击中学会先挡住、再出手，只借树一次。' if sid=='s32' else '一鞭起风，风压击退青年。大妖扑击落地时露出主根，他挡开回鞭斩根。'
  fs.update(purpose=purpose,background='bgForest4',time='雨后林荫')
  bs.update(purpose=purpose,question=purpose,time=fs['time'])
  for group,z in doc.items():
   if sid!=group.split('_')[1]:continue
   g=copy.deepcopy(z['row']);gg=dict(id=group.split('_')[-1],shots=[])
   assert not shot_pack.model_problems(g,'seedance2.5'),shot_pack.model_problems(g,'seedance2.5')
   assert not shot_pack.shot_problems(ep,dict(g,scene=sid)),shot_pack.shot_problems(ep,dict(g,scene=sid))
   ch=sid+('b' if gg['id']=='g2'else '')
   rows=[r for r in pc['items']if r['chapter']==ch]
   refs=g['refs'][:-1]
   assert len(rows)==len(z['beats']) and abs(sum(r['end']-r['t']for r in rows)-z['length'])<.001
   for r,beat in zip(rows,z['beats'],strict=True):
    assert abs(r['t']-byid[ch]['t']-beat['t'])<.001
    num='st'+str(1+len(fs['shots']));k='ep1_'+sid+'_'+num
    pic=root/r['image'];pol['review'][sha(pic)]=rel(pic)
    action=beat['direction'];key=beat['action'];dur=round(r['end']-r['t'],6)
    cam='侧前方中远景，全身入画，画左为青年，画右为叶妖，接触后才卸力。'
    shot=dict(id=num,point=key,action=action,beats=action,duration=dur,camera=cam,blocking=z['action'],lighting=fs['time'],dialogue=[],cast=['c1',z['assets'][3]],background='bgForest4')
    fs['shots'].append(shot);gg['shots'].append(num);g['shots'].append(k);changed.append(k)
    txt=k+'\n时长：4秒\n比例：16:9\n参考：'+'、'.join(chr(96)+r0['key']+'=>@'+chr(96)for r0 in refs)+'\n雨后实景，同一长身佩刀、衣着和挎包。'+cam+key+'。'+action+'闭口，只收动作声，无字幕音乐。'
    ps['shots'].append(dict(id=k,text=txt,refs=refs))
    bs['shots'].append(dict(shot,key=k,shotDir=rel(pack6(k).parent),sourceLinks=[dict(label='已审动作预演',url=read(W/'published.json')['clips'])],packPrompt='',inserts=[],adaptation=action,handleDuration=4,image=dict(path=rel(pic),mtime=int(pic.stat().st_mtime*1000)),reviewOnly=True))
   fs['groups'].append(gg);ps['groups'].append(g)
  bs['total']=round(sum(t['duration']for t in bs['shots']),5);ps['source']=shot_pack.scene_revision(fs,film['source_revision'])
 assert len(changed)==45
 retired=sorted(set(old)-set(order+changed))
 save(L/'scope_change.json',dict(shots=changed,groups=order,priorOnly=retired,priorOnlyAction='仅留作旧版归档，不再使用'))
 for f,new in zip(files,[film,prompt,sboard,pol]):save(L/'candidate'/f.name,new)
 print('staged',len(changed),'priorOnly',retired,flush=True)
 if 'apply'not in sys.argv:return
 review()
 for k in set(changed+old+order):
  p=pack6(k);dest=prior/'packs'/k
  if p.is_dir()and not dest.exists():shutil.copytree(p,dest)
 for f in files:
  assert sha(f)==read(prior/'base.json')[rel(f)]or read(f)==read(L/'candidate'/f.name),f
 for f in files:
  if read(f)!=read(L/'candidate'/f.name):save(f,read(L/'candidate'/f.name))
def sync():
 from concurrent.futures import ThreadPoolExecutor
 shots,err=shot_pack.episode_problems(ep);assert not err,err
 records={s['id']:s for s in shots}
 def one(k):
  p=pack6(k)
  assert k in records and not records[k].get('stale'),(k,str(records.get(k,{}).get('stale')))
  assert not shot_pack.run(ep,k,True,True),k
  assert shot_pack.state(p,records[k])=='ok'
  m=read(p/'manifest.json');v=reference_use.inspect_pack(root,ep,p,m);assert not v,(k,v)
  if k in order:
   assert (p/'prompt.txt').read_text('utf-8-sig').strip()==doc[k]['prompt'].strip()
   assert [r['kind']for r in m['refs']]==['image']*6+['video']
   ref=m['refs'][-1];assert sha(p/ref['upload'])==read(L/'approval.json')['clips'][k],ref
  return k
 with ThreadPoolExecutor(4)as ex:ok=list(ex.map(one,order+read(L/'scope_change.json')['shots']))
 save(L/'synced.json',dict(ok=ok));print('packs',len(ok))
if __name__=='__main__':
 stage()
 if 'apply'in sys.argv:sync()
