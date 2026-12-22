from boards import *
policy=read(reg)
allp=[src02,folders[2]]+[navitems[f's{i}']for i in (7,12,14,16)]
for f in allp:
 file=dest/(f.name+'.json');q=read(file)
 for i in q['items']:
  sid=i['chapter']
  if not 7<=int(sid[1:])<=16:continue
  for pack in i['referencePacks']:
   for pic in pack['images']:
    if sha(root/pic['path']) in policy['review']:
     k=Path(pic['path']).name.split('_')[0]
     alt={'bg14':'bg8','bg23':'bg9','bg27':'bg43','bg33':'bg33'}[k]
     bg=next((bs/'background/yuhang').glob(alt+'_*'))
     path=bg/'views/set_v2.png' if alt=='bg33'else bg/(bg.name+'.png')
     name={'bg14':'客栈门面 · 侧角','bg23':'余杭水岸 · 栈桥','bg27':'只看棚檐与石岸','bg33':'后厨 · 灶台空景'}[k]
     pic.update(**still(path),name=name)
     if k=='bg27':i['note']=i['detail']+'｜河堤图只看棚檐与石岸，摊面放鲜鱼和空虾篓。'
    assert sha(root/pic['path'])not in policy['review']
  if sid=='s12' and i['shot']=='st1':i['note']='买虾路上，逍遥经过药铺，忍不住往里探头。老人误以为他也来买药。'
 save(file,q)
print(stamp(),'review only images isolated')

