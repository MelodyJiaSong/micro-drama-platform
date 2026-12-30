from breezerefs import *
from tools import shot_take, reference_use
import re
pg=whole/'preview.json'
v=rd(pg)
def validate():
 jobs,bad=sp.episode_problems(E);assert not bad,bad
 by={j['id']:j for j in jobs}
 assert not shot_take.filming_checks(E,keys)
 assert v['sha256']==sha(v['video'])==rd(whole/'_internal/verified45.json')['video']
 assert len(v['items'])==238 and round(v['duration']*24)==17594
 opts=sp.es.settings(D).get('prompt',{})
 assert shot_take.stage_resolution(opts,'final')=='720p' and opts.get('model','seedance2.5')=='seedance2.5' and opts.get('ratio','16:9')=='16:9',opts
 base=rd(old/'timeline.json')
 prev=rd(old/'assembly_plan.json')['sequence']
 seq=[];plan={};images={};packets={};mats=[];timeline=v['items'];texts=[];meta=rd(whole/'_internal/timeline.json')
 for k in keys:
  j=by[k];folder=pack(k);m=rd(folder/'manifest.json')
  assert not j.get('stale') and not sp.model_problems(j,'seedance2.5') and sp.state(folder,j)=='ok' and not(folder/sp.INVALID).exists(),k
  assert not reference_use.inspect_pack(R,E,folder,m),k
  t=(folder/'prompt.txt').read_text('utf8')
  assert sp.filled(j['text'],j['refs']).strip()==t.strip()
  dur=int(re.search(r'时长：(\d+)秒',t)[1]);assert 4<=dur<=30
  s=base[k]['scene']
  if s<32:rows=[z for z in timeline if round(z['t']*24)==base[k]['first']]
  else:rows=[z for z in timeline if z['chapter']==j['scene'] and 'ep1_'+z['chapter']+'_'+z['shot']in j['shots']]
  assert len(rows)==(1 if s<32 else len(j['shots'])),(k,len(rows))
  left=round(rows[0]['t']*24);right=round(rows[-1]['end']*24)
  assert 0<right-left<=dur*24,(k,left,right,dur)
  pts=[]
  for x in rows:
   txt=x.get('subtitle','')
   if txt and txt not in pts and txt not in t and s>=32:pts.append(txt)
  if s in [32,33]:pts=[txt for a,b,txt in subs if left<=a*24+3905<right]
  texts.append(t+('剪辑心声或回忆，不进现场对白：'+' / '.join(pts) if pts else ''))
  plan[k]=dict(scene=s,duration=dur,first=left,last=right,shots=[x['shot']for x in rows],post=pts)
  packets[k]=dict(manifest=sha(folder/'manifest.json'),duration=dur,uploads=[sha(folder/x['upload'])for x in m['refs']],prompt=m['prompt_sha256'])
  mats.extend([folder/'prompt.txt',folder/'manifest.json'])
  for q in m['refs']:
   assert sha(q['src'])==sha(folder/q['file'])==q['sha256'],(k,q)
   if q['kind']=='image':
    assert not any(p in q['src'] for p in ['/previews/','/storyboard/','ZL75','ZL60','/planning/'])
    if q['key'].startswith('c34'):assert q['sha256']in rd(whole/'_internal/verified45.json')['actor_hashes']
    images[q['key']]=q['src']
   if q['kind']=='video':assert s in [32,33] and Path(q['src']).resolve().parent==T and len(info(folder/q['upload']))==1
   mats.extend([R/q['src'],folder/q['upload']])
  assert not any(rd(z)['manifest']['prompt_sha256']==m['prompt_sha256'] for z in (folder.parent/'renders/.pending').glob('*.json')),k
  assert not any(rd(z)['prompt_sha256']==m['prompt_sha256'] for z in (folder.parent/'renders').glob('*/generation.json')),k
 for j,item in enumerate(timeline):
  a=round(item['t']*24);b=round(item['end']*24)
  matches=[k for k,t in plan.items()if t['first']<=a<t['last']]
  if matches:
   k,=matches;assert b<=plan[k]['last']
   seq.append(dict(index=j,first=a,stop=b,replace=k,offset=a-plan[k]['first'],shot=item['title']))
  else:
   z=prev[j];assert z['first']==a and z['stop']==b and sha(z['keep']['path'])==z['sha']
   seq.append(dict(index=j,first=a,stop=b,keep=z['keep'],sha=z['sha']))
 assert len(keys)==34 and sum('keep'in x for x in seq)==35
 wr(T/'timing.json',dict(master=v['sha256'],groups=plan,edit=seq,hits=meta['hits']))
 wr(T/'check.json',dict(keys=keys,images=images,packs=packets,inputs=list(dict.fromkeys(rel(m)for m in mats))))
 brief='独立观众审查第三集改拍稿及实际生成参考。前情为逍遥回到客栈见婶婶病危，为求药闯仙灵岛。陌生客交给他破天锤，说明敲碎六尊石像可破阵，另给避瘴的药丸。他收好锤、吞药，请船家冒雨送他上岛。开头只补前三条，后续为林战、破阵、桃花泉和水月宫。除列出的镜头之外，风、心声、追雷七响等按剪辑加。请检查实际拍摄文字与图像，重点动作动机、物件与位置连续、人物对白反应、故事可理解性，明确是否愿意看下去，区分风险与必须改的矛盾。请以通过或不通过开头，给出证据和理由，450字内。只评投拍资料，未看成片。'+'\n\n'+'\n\n'.join(texts)
 h=hashlib.sha256((brief+sha(T/'check.json')).encode('utf8')).hexdigest()[:12]
 aud=R/'.audit/adhoc_agents/2026-12-22'/('ep03_breeze_'+h);aud.mkdir(parents=True,exist_ok=True)
 grid('production45/identity',list(images.items()),5,265,156)
 shutil.copy2(T/'identity.jpg',aud/'identity.jpg')
 for n in ['check_mix_1','check_mix_2']:shutil.copy2(W/(n+'.jpg'),aud/(n+'.jpg'))
 (aud/'review.txt').write_text(brief,'utf8')
 d=dict(files={rel(f):sha(f)for f in [aud/'review.txt',*aud.glob('*.jpg'),pg,T/'check.json',T/'timing.json',FI,PR]},work=rel(aud),hash=h)
 wr(T/'dispatch.json',d)
 print(rel(aud),len(keys),len(images),sum(x['duration'] for x in plan.values()),flush=True)
if __name__=='__main__':validate()

