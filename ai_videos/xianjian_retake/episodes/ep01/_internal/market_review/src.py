from market import *
import numpy as np,soundfile as sf
def pull(n):
 return read(ep/'previews'/('s'+str(n)+'_review_v'+str({8:3,9:2}.get(n,1)))/'_internal/sources.json')
old={n:pull(n)for n in ns}
if __name__=='__main__':
 for n in ns:
  x=old[n]; print(n,'score',[(Path(v['file']).name,round(v.get('start',0),1))for v in x['score']])
  if n==8:print(str(x['score'])[:379])
  for z in x['voices']:
   f=root/z['path'];v=sf.info(f);t=v.duration
   print(z['id'],round(z['offset'],2),round(t,2),round(z['gain_db'],1),end=';')
  print()
 print([(a,round(sf.info(f).duration,1))for a,f in [(p.name,p)for p in (ep/'audio/music/ep01_master720/_internal').glob('*/*.wav')]][:21])
 print(list(x['voices'][0]));print([y.name for y in (drama/'_internal/music/performance').glob('*')][:14])
 print('a',list(read(reg)['allowed'])[:1])
 print('ASR',str(read(d/'transcripts/episode2.json')['actual_transcription']['words'][:1])[:169])
