from scout import *
book=A/'_internal/continuity.json';raw=book.read_bytes();v=rd(book);groups=v['groups']
idmap={z['id']:z for g in groups for z in g['cards']};gm={g['id']:g for g in groups}
idx=rd(I/'index.json')
def add(z,lab,path):
 assert (R/path).is_file(),path
 if not any(q['path']==path for q in z['images']):z['images'].append(dict(label=lab,path=path))
def insert(z,lab,k):
 p=idx[k]['path'];z['images']=[x for x in z['images']if x['path']!=p];z['images'].insert(0,dict(label=lab,path=p))
 home=rel(Path(p).parent.parent if k.startswith('c')else Path(p).parent);z.setdefault('origins',[])
 if home not in z['origins']:z['origins'].append(home)
for key,name in [('sick','sickbed'),('door','inn'),('medicine','medicine'),('salt','salt'),('dock','pier'),('boat','landing'),('tide','landing'),('wood','path'),('peach','willow'),('garden','courtyard'),('alchemy','pill'),('spring','clearwell'),('maze','lotusmaze')]:
 z=idmap[name];doc=Path(idx[key+'1']['path']).with_name(key+'.md')
 for n,lab in enumerate([x[3:]for x in doc.read_text('utf8').splitlines()if x.startswith('## ')],1):
  add(z,('滩头'if key=='tide'else '船边'if key=='boat'else '勘景')+' · '+lab,idx[key+str(n)]['path'])
add(idmap['c2'],'病中素麻里衣 · 三视图',idx['ill']['path'])
if 'islefoes' not in gm:
 g=dict(id='islefoes',name='仙灵岛 · 林中精怪',kind='characters',cards=[])
 groups.insert(groups.index(gm['locals'])+1,g)
 for key in ('leafimp','leafspirit'):
  g['cards'].append(idmap[key]);gm['wild']['cards'].remove(idmap[key])
 gm['wild'].update(name='仙灵岛 · 气疗术',kind='props')
for key,ref,skill in [('leafimp','c72','伏低扑咬'),('leafspirit','c73','卷藤横扫')]:
 z=idmap[key];home=fold(ref);doc=(home/(home.name+'.md')).read_text('utf8')
 z['origins']=[x for x in z.get('origins',[])if '/characters/'in x and not x.endswith('/views')]
 z['summary']=doc.split('\n\n')[1]
 z['role']='林中精怪 · '+skill
 z['images']=[x for x in z['images']if 'attack'not in x['path']]
 for x in z['images']:
  if '/props/'in x['path']:x['label']='早期造型对照 · 不作参考'
 insert(z,'拍摄定妆 · 正面、侧面、背面',ref)
 z['images'].insert(1,dict(label='动作分解 · '+skill+' · 审看用',path=idx['attack'+ref[1:]]['path']))
 for j,lab in [('front','正面'),('side','侧面'),('back','背面')]:add(z,lab,rel(home/'views'/(home.name+'_'+j+'.png')))
 if rel(home)not in z['origins']:z['origins'].append(rel(home))
for k,id,name,role in [('p28','lingzhired','赤棕灵芝','药铺赠药'),('p29','knife','长身佩刀','林中防身'),('p30','hempbag','灰麻行囊','一路随身')]:
 if id not in idmap:
  z=dict(id=id,name=name,role=role,images=[],related=[],sources=[],shots=[],origins=[],evidence='沿用第三集定妆与道具比例。')
  gm['props']['cards'].append(z)
 else:z=idmap[id]
 z['summary']=Path(idx[k]['path']).with_suffix('.md').read_text('utf8').split('\n\n')[1]
 if k=='p29':
  z['images']=[x for x in z['images']if '/p17_' not in x['path']]
 insert(z,'拍摄定妆 · '+name,k)
assert len({z['id']for g in groups for z in g['cards']})==sum(len(g['cards']) for g in groups)
bak=I/'before_cards.json'
if not bak.exists():bak.write_bytes(raw)
tmp=I/'continuity.next';wr(tmp,v);assert book.read_bytes()==raw;tmp.replace(book)
print('cards',len(groups),sum(len(g['cards'])for g in groups))
