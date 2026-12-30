from base import *
if __name__=='__main__':
 pending=[k for k in reversed(list(packs)) if packs[k]['status']=='pending' and packs[k]['version']=='base-01' and not (folder(packs[k])/'expressions.log').exists()]
 with concurrent.futures.ThreadPoolExecutor(3) as pool:
  for i in range(0,len(pending),3):
   if sum(bool(r) for r in pool.map(facejob,pending[i:i+3]))>=2:break
