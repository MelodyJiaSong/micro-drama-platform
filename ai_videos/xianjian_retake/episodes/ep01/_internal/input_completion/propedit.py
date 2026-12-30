from revise import *
from tools.asset_registry import verify_file
def refresh():
 mapping=read(w/'mapping.json');characters();revise('s21',mapping)
 bysubject={a['subject']:a for a in assets.values() if a['category']=='道具'}
 review=read(ep/'_internal/reference_use.json')['review']
 props=[]
 for k,rows in read(w/'design.json').items():
  if k not in ('s1','s2','s3','s4','s5','s6','s21','s27','s34','s36','s37','s84'):continue
  for pick,r in zip(scenes[k]['shots'],rows,strict=True):
   lst=[assets[q['id']] for q in pick['references'] if assets[q['id']]['category']=='道具']
   selid=None
   if r['key']=='s21_st3':selid='p29'
   if r['key'] in ['s27_st1','s27_st8','s37_st3','s37_st4'] or k in ('s34','s36') and '锤' in r['detail']:selid='p12'
   if r['key'] in ['s37_st6','s37_st7']:selid='p25'
   if r['key'] in ['s27_st4','s27_st7']:selid='p13'
   if r['key'] in ['s84_st1','s84_st2','s84_st3']:selid='p14'
   if selid:lst=[bysubject[selid]]
   for a in lst:
    assert a['sha256'] not in review and a['kind']=='image' and sha(Path(a['path']))==a['sha256']
    a.update(slot='prop',status='current')
    props.append(a['id'])
   pick['references']=[x for x in pick['references'] if assets[x['id']]['category']!='道具']+[ref(a) for a in lst]
 Registry.model_validate(reg);print(len(props),len(set(props)))
 if 'write' in sys.argv:
  save(regpath,reg);save(sel,doc);save(w/'mapping.json',mapping)
if __name__=='__main__':refresh()
