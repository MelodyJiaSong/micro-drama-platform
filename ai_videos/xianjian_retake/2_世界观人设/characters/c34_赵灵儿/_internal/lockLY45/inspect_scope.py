from boards import *
def report():
 for f in (nav,cc,fp,sb,pp,ep/'_internal/reference_use.json',ep/'audio_preview.json'):
  t=f.read_text(encoding='utf8')
  print(f.name,[(v,t.count(v)) for v in ['ZL75','zl75','lock75','c34_', 'c34','ly45','LY45','_arc_v6','人物卡_LY']])
 n=read(nav)
 for a in ['scenePreviews','sceneCuts']:print(a,[r['path'].split('/')[-1] for r in n[a]])
 for f in p.glob('*/preview.json'):
  t=f.read_text(encoding='utf8')
  if 'ZL75'in t or 'c34_'in t or 'lock75' in t or 'zl75' in t or '灵儿'in t:print(f.parent.name,[(v,t.count(v))for v in ('ZL75','c34_','lock75','zl75','灵儿')])
 for f in p.glob('*/audio_preview.json'):
  if '_arc_v'in f.parent.name:continue
  t=f.read_text(encoding='utf8')
  if 'lock75'in t or 'ZL75'in t:print(f.parent.name,t.count('lock75'),t.count('ZL75'))
 print('boards',[(s['id'],len(s['shots']))for s in read(sb)['scenes'][-18:]])
 print('planning changes')
 for a,b in read(prev/'plan-index.json').items():
  if sha(b['frame'])!=b['sha256']:print(a,end=' ')
 print()
 print('c34 card',[(k,len(str(v)))for k,v in card(read(cc)).items()])
 print('old releases')
 print([(n,len(read(prev/f'uses{n}.json')))for n in range(1,11)])
 print('shots different',[(r['scene'],r['shot'])for r in card(read(cc))['shots'] if r['scene']+'_'+r['shot']not in read(prev/'plan-index.json')][:45])
 print('view',str(read(ep/'_internal/reference_use.json')['assets'].get(rel(li/'views/c34_赵灵儿_views.png')))[:460])
if __name__=='__main__':report()
