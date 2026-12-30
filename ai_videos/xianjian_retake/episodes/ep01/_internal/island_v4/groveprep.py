from grovebase import *
from tools import scene_board
res=I/'rim/rescue'
prior=loc/'before';prior.mkdir(exist_ok=True)
rf=read(loc/'refs.json')
book=read(mf);idx={x['id']:x for x in board['items']}
doc=read(loc/'proposal.json');rescue=read(res/'proposal.json')
order=list(doc)+list(rescue)
codes={sid:[] for sid in ['s31','s32','s33','s34']}
reg=reference_use.policy_for(ep)
def accept(z):
 c=read(z/'check.json');a=root/c['evidence'];br=read(z/'brief.json')
 assert c['conclusion'].lstrip('*').startswith('通过'),c['conclusion']
 assert sha(a)==c['source']and read(a)['question']==br['question']and br['source']==sha(z/'proposal.json') and all(sha(root/f)==v for f,v in read(a)['refs'].items())
 return c
def stage():
 for z in [loc,res]:accept(z)
 change=[fi,pp,sb,reg]
 grant=read(loc/'grant.json')
 if not (prior/'start.json').exists():
  assert all(sha(root/k)==h for k,h in grant['bind'].items())
  for f in change+[drama/'production_checklist.json',drama/'production_checklist.md']:shutil.copy2(f,prior/f.name)
  save(prior/'start.json',{rel(f):sha(f)for f in change})
 f,p,b,pol=[read(prior/x.name)for x in change]
 stash=loc/'candidate';stash.mkdir(exist_ok=True)
 for i,x in idx.items():pol['review'][sha(root/x['image'])]=x['image']
 ups={}
 for pack in book['packs'].values():
  for y in pack['assets']:
   name=y['asset'];r=rf[name];image=r['path'];a=y['original'];u=y['sha']
   assert sha(root/image)==a and sha(root/y['upload'])==u and a not in pol['review'] and u not in pol['review']
   if image not in pol['assets']:
    assert name in ['sea','dock','air','field','start','wall','platform','haze']
    pol['assets'][image]=dict(sha256=a,upload=u,use='plate',bindings=[[r['key'],r['role']]])
    pol['allowed'][a]=sorted(set(pol['allowed'].get(a,[])+['plate']))
   assert pol['assets'][image]['upload']==u
   assert ups.setdefault(r['key'],u)==u
 changed=[];groups={};mapping={}
 for sid in codes:
  fs=sc(f,sid);ps=sc(p,sid);bs=next(v for v in b['scenes']if v['id']==sid)
  keep=[(s,attr,s[attr])for s,attr in [(fs,'shots'),(fs,'groups'),(ps,'shots'),(ps,'groups'),(bs,'shots')]]
  for s,attr,_ in keep:s[attr]=[]
  fs['purpose']={'s31':'从海上靠岸，独行中觉察窥视与逆风。','s32':'遇袭先格挡，第二次才敢出刀。','s33':'断藤、试刀受挫、避风，趁叶甲被断枝卡住斩根。','s34':'登上高堤才看见路断。再寻找荷阵中能走的方向。'}[sid]
  fs['time']='雨后半明的薄雾'if sid=='s34' else '海上阴云'if sid=='s31'else'雨后林荫'
  bs.update(purpose=fs['purpose'],time=fs['time'],question=fs['purpose'])
  for key,z in doc.items():
   if key.split('_')[1]!=sid:continue
   g=copy.deepcopy(z['row']);gg=dict(id=key.split('_')[2],shots=[])
   groups[key]=[];codes[sid].append(key)
   for pos,name in enumerate(z['frames']):
    cell=idx[name];group=book['packs'][cell['referencePacks'][0]['key']]
    names=[r['asset']for r in group['assets'] if r['asset']not in ['start','wall','haze']]
    if sid=='s34' and 'platform'not in names:names=['platform',*names]
    id0='st'+str(len(fs['shots'])+1+(23 if sid=='s34'else 0));k='ep1_'+sid+'_'+id0
    mapping[name]=dict(group=key,shot=k,board=cell['chapter']+'_'+cell['shot'])
    label=cell['title'].split(' · ')[-1];note=cell['note']
    if name=='t4':note='半断粗枝在风歇时回摆钩住甲缝，大妖无法合甲，露出主根。'
    if name=='s3':note='错开的硬叶将刀弹出，藤鞭再击刀背。他转身跑回老树。'
    if name=='w1':note='长刀已经在鞘内，他循声走出树林。'
    dur=round(cell['end']-cell['t'],6)
    dialogue={'a3':[('张四','瞧前头！快到了。')],'b3':[('张四','总算靠岸了。逍遥老弟，你可要早去早回啊！'),('李逍遥','谢谢啦！')]}.get(name,[])
    direc='同一侧拍清空间，接触瞬间全身实速，反应换近景'if sid in ['s32','s33']else'按视线衔接，保留前景遮挡和实景纵深'
    refs=[rf[n]for n in names]+[rf[v]for v in (['c29v']if name=='a3'else['c29v','c1v']if name=='b3'else[])]
    cast=[v for n,v in [('actor','c1'),('sailor','c29'),('c72','c72'),('c73','c73')]if n in names]
    d=dict(id=id0,point=label,action=note,beats=note,duration=dur,camera=direc,blocking=z['action'],lighting=fs['time'],dialogue=[dict(speaker=u,text=v,direction='说给对方听，视线有落点')for u,v in dialogue],cast=cast,background=next(r['key'].split('_')[0]for r in refs if r['key'].startswith('bg')))
    fs['shots'].append(d)
    txt=k+'\n时长：%d秒\n比例：16:9\n参考：'%max(4,math.ceil(dur+.4))+'、'.join(chr(96)+r['key']+'=>@'+chr(96)for r in refs)+'\n'+z['common']+'\n'+direc+'。'+note+'\n'+('\n'.join(u+'：'+v for u,v in dialogue)if dialogue else'无台词，内心反应不动口。')+'\n仅同期动作与环境声，无字幕或音乐。'
    ps['shots'].append(dict(id=k,text=txt,refs=refs));changed.append(k);gg['shots'].append(id0);g['shots'].append(k)
    fp=root/cell['image'];groups[key].append(rel(fp))
    bs['shots'].append(dict(d,key=k,shotDir=rel(pack6(k).parent),sourceLinks=[dict(label='林战双视图',url='/episode-preview?path='+rel(preview)+'&audio=1')],packPrompt='',inserts=[],adaptation=note+(' '+cell['subtitle']if '心声'in cell['subtitle'] else ''),handleDuration=max(4,math.ceil(dur+.4)),image=dict(path=rel(fp),mtime=int(fp.stat().st_mtime*1000)),reviewOnly=True))
   ps['groups'].append(g);fs['groups'].append(gg)
  if sid=='s34':
   for s,attr,original in keep:s[attr].extend(original)
  else:fs['background']=fs['shots'][0]['background']
  bs['total']=round(sum(x['duration']for x in bs['shots']),5);ps['source']=shot_pack.scene_revision(fs,f['source_revision'])
 # 已有的码头抵达动作不变，改正求助与船家答话的次序。
 sid='s30';fs=sc(f,sid);ps=sc(p,sid);bs=next(v for v in b['scenes']if v['id']==sid)
 updated=copy.deepcopy(rescue['ep1_s30_g1']['goal']);updated.pop('scene')
 assert ps['groups'][0]['id']==updated['id']
 ps['groups'][0]=updated
 for j,(label,note,secs,dlg)in enumerate([
 ('向众人求船','青年对着几位船家抱拳，说完停下来等答复。',10,[('李逍遥','各位船家，我婶婶病危，我得去仙灵岛求仙丹。谁肯送我一程？')]),
 ('老船家的担心','众人互望，老船家指点暗流。',6,[('渔翁','仙灵岛四面都是暗流。就是上了岸，也找不到通道。')]),
 ('认出水生叔','青年转向戴斗笠的熟人，船工指向身后的浪。',7,[('李逍遥','水生叔！'),('水生叔','风浪这么大，你不要命了？')])]):
  up=dict(point=label,action=note,blocking=note,beats=note,duration=secs,dialogue=[dict(speaker=u,text=v,direction='对视')for u,v in dlg])
  fs['shots'][j].update(up);bs['shots'][j].update(**up,adaptation=note,packPrompt='',handleDuration=secs)
  k=ps['shots'][j]['id'];changed.append(k)
  head=updated['text'].split('暴风雨将至')[0].replace('时长：23秒','时长：%d秒'%secs).replace(updated['id'],k)
  ps['shots'][j]=dict(id=k,text=head+'阴云下的木栈桥。'+note+'只收现场对白和环境声，无音乐和字幕。\n'+'\n'.join(u+'：'+v for u,v in dlg),refs=updated['refs'])
 ps['source']=shot_pack.scene_revision(fs,f['source_revision']);bs['total']=sum(x['duration']for x in bs['shots'])
 b['notes']=[re.sub(r'47 场 · [0-9]+ 镜',f"47 场 · {sum(len(n['shots'])for n in b['scenes'])} 镜",ln)for ln in b.get('notes',[])]
 b['links']=[dict(label='第三集 · 林战双视图',href='/episode-preview?path='+rel(preview)+'&audio=1')]+[v for v in b['links']if 'ep03_grove_boards'not in v['href']]
 assert len(changed)==81 and len(mapping)==78
 for x,data in zip(change,[f,p,b,pol]):save(stash/x.name,data)
 save(loc/'affected.json',dict(shots=changed,keys=order,groups=groups,mapping=mapping,uploads=ups))
 for x in change:
  if read(x)==read(stash/x.name):continue
  assert sha(x)==read(prior/'start.json')[rel(x)],x
  tmp=x.with_suffix('.grove.tmp');shutil.copyfile(stash/x.name,tmp);os.replace(tmp,x)
 print('staged',len(changed),len(order),flush=True)
def sync():
 u=read(loc/'affected.json');bk=prior/'media'
 from concurrent.futures import ThreadPoolExecutor
 shots,err=shot_pack.episode_problems(ep);assert not err
 rows={k['id']:k for k in shots}
 def one(k):
  src=pack6(k)
  if src.exists()and not(bk/k).exists():shutil.copytree(src,bk/k)
  assert k in rows and not rows[k].get('stale')
  assert not shot_pack.run(ep,k,True,True)
  assert shot_pack.state(src,rows[k])=='ok',k
  m=read(src/'manifest.json');q=reference_use.inspect_pack(root,ep,src,m)
  assert not q,(k,q)
  assert not any(r['kind']=='video'for r in m['refs'])
  for r in m['refs']:
   if r['kind']=='image'and not k.startswith('ep1_s30_'):assert sha(src/r['upload'])==u['uploads'][r['key']]
  return k
 with ThreadPoolExecutor(4)as t:
  ok=list(t.map(one,order+u['shots']))
 assert len(ok)==95
 save(loc/'synced.json',dict(ok=ok))
 print('all synced',len(ok))
if __name__=='__main__':
 stage();sync()
