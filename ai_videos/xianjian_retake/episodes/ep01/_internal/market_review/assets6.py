from pass6 import *
cards6={x['id']:x for g in read(cc)['groups']for x in g['cards']}
def ci(key):return root/cards6[key]['images'][0]['path']
if __name__=='__main__':
 allf=[('bg'+str(n),place(n))for n in [1,6,9,11,14,23,25,30,32,39,43,45,47,48,49,50,51,52,53,54,55,56,57,58,59,60,61,62,74]]+[(key,ci(key))for key in ['landing','path','forest','willow','spark','lotusmaze','mazestart','mazeleaf','leafboard','leafride','leafturn','mazepost','guardianward','mercy']]+[('p'+str(n),obj(n))for n in [5,12,13,16,17,18,19,20,21,22,23,24,25]]
 blocked=set(read(reg)['review'])|{finger(root/x[f])for k in groups6 for i in original(k)['items']for x in i['frames']for f in ['original','image']}
 print('blocked',[(id,p.name)for id,p in allf if finger(p)in blocked])
 panel(allf,a/'obj_',180,111,6,30)
 for k in groups6:
  for i in original(k)['items']:
   for x in i['frames']:
    if finger(root/x['original'])==finger(obj(17)):print(i['chapter'],i['shot'],'is p17')
 print([(p.relative_to(bs).as_posix()) for p in (bs/'props/p17_短刀').rglob('*.png')])
 print([(n,read(src6(n)/'sources.json')['voices'][0]['id'])for n in range(17,32)])
