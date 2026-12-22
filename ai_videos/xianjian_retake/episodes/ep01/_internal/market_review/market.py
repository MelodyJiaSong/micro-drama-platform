from boards import *
from current import park4,live
from PIL import Image
import copy,hashlib
b=Path(__file__).resolve().parent
orig=page(src02)
bk=read(bp)
scs=bk['scenes'][6:16]
ns=list(range(7,17))
pages={'s7-s16':src02,**{'s'+str(n):navitems['s'+str(n)]for n in ns}}
items={(i['chapter'],i['shot']):i for i in orig['items']}
def info():
 print(src02,bp,orig.keys(),len(items),len(orig['cues']),orig['duration'],orig['audio'])
 print(list(scs[0]),list(scs[0]['shots'][0]))
 print(str(orig['items'][0])[:685])
 for sc,m in zip(scs,orig['chapters']):
  sid=m['id'];print(sid,m['title'],len(sc['shots']),round(m['t'],1))
  print(' '.join(v['who']+'：'+v['text']for v in orig['cues']if v['chapter']==sid))
 print('END',str(orig.get('navigation'))[:200],str(orig.get('motion'))[:100], list(read(nav)))
if __name__=='__main__':info()
