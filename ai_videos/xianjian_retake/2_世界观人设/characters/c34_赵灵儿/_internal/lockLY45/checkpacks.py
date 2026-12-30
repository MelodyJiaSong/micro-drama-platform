from role import *
def main():
 jobs,bad=shot_pack.episode_problems(ep)
 assert not bad,bad
 target=[item['id'] for s in read(pp)['content']['scenes']for item in s['groups']+s['shots']if rel(src)in str(item.get('refs'))]
 assert len(target)>=52 and rel(former)not in str(read(pp))
 hits=[];states=collections.Counter();issues={}
 for job in jobs:
  k=job['id'];folder=shot_pack.shot_dir(ep,job['scene'],k)/shot_pack.PACK
  st=shot_pack.state(folder,job);states[st]+=1
  if job.get('stale') or st!='ok':
   issues[k]=job.get('stale')or st
   continue
  if k not in target:continue
  mf=read(folder/'manifest.json')
  problems=reference_use.inspect_pack(root,ep,folder,mf)
  assert not problems,(k,problems)
  for ref0 in (src,sheet):
   rec=next(x for x in mf['refs'] if x['src']==rel(ref0))
   assert sha(ref0)==rec['sha256']==sha(folder/rec['file'])
   assert sha(folder/rec['upload'])==read(ep/'_internal/reference_use.json')['assets'][rel(ref0)]['upload']
  hits.append(k)
 print('states',states,'issues',str(issues)[:400],'LY45',len(hits),flush=True)
 save(w/'packcheck.json',dict(states=states,issues=issues,hits=hits,sources=[sha(src),sha(sheet)]))
 assert set(hits)==set(target)and not issues
if __name__=='__main__':main()
