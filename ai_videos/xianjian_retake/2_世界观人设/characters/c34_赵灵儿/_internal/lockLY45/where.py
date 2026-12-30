from boards import *
def enumeratePaths(d,key='',scope=''):
 if isinstance(d,(str,float,int))or d is None:
  if re.search('ZL75|lock75|zl75|c34_赵灵儿|赵灵儿表情对照',str(d)):yield (key,str(d))
 elif isinstance(d,dict):
  for k,v in d.items():yield from enumeratePaths(v,key+'/'+k)
 elif isinstance(d,list):
  for v in d:yield from enumeratePaths(v,key+'/[]')
for f in [nav,cc,sb,pp,ep/'_internal/reference_use.json',p/'ep03_island_full/preview.json',p/'first_meeting_zl75/preview.json',p/'ep03_spring_game/preview.json']:
 ctr=collections.defaultdict(list)
 for k,v in enumeratePaths(read(f)):ctr[k].append(v)
 print(f.name,f.parent.name)
 for k,v in list(ctr.items())[:14]: print(k[-66:],len(v),v[0][-85:])
print('board shots')
for s in read(sb)['scenes']:
 hits=[(x['id'],x.get('image',{}).get('path','').split('/')[-1])for x in s['shots']if 'lock75'in str(x)]
 if hits:print(s['id'],hits)
