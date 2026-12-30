from thunderstudy import *
store=A/'_internal'
def push(file,change):
 old=file.read_bytes();data=rd(file);change(data)
 tmp=file.with_suffix('.bank-v2');wr(tmp,data)
 if not (home/('before_'+file.name)).exists() and file.parent==store:(home/('before_'+file.name)).write_bytes(old)
 assert file.read_bytes()==old;tmp.replace(file)
def nav(doc):
 items=doc['sourceReels'];new=dict(id='g95',title='桃花泉 · 追雷与雷咒',path=rel(dest),collection='仙灵岛 · 探路')
 assert all(x['id']!='g95'or x['path']==rel(dest)for x in items)
 doc['sourceReels']=[new]+[x for x in items if x['path']!=rel(dest)]
def record(doc):
 rec=next(c for g in doc['groups']for c in g['cards']if c['id']=='c34')
 v=rd(dest/'preview.json');ev=rd(work/'evidence.json')
 stud=rec['studies'];labels={g['label']for g in ev['cards']}
 stud['groups']=[g for g in stud['groups']if g['label']not in labels]+ev['cards']
 rec['sources']=[x for x in rec['sources'] if not x.get('replay',{}).get('video','').startswith(rel(dest)+'/')]
 for tag in ['bank1','battle1','battle2']:
  item=next(e for e in v['items']if e['chapter']==tag);c=next(e for e in v['chapters']if e['id']==tag)
  rec['sources'].append(dict(label='雷咒 · '+c['title'],path=item['image'],replay=dict(video=v['video'],time=item['t'])))
def backlink(doc):
 doc['navigation']=[dict(label='实机素材 · 追雷与雷咒',href=link(dest))]+[l for l in doc['navigation']if l['href']!=link(dest)]
if __name__=='__main__':
 push(store/'review_navigation.json',nav);push(store/'continuity.json',record)
 for p in [spring,root]:push(p/'preview.json',backlink)
 print('published',link(dest))
