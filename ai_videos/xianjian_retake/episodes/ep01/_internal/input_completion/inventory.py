from base import *
sh=ep/'_internal/scene_shots'
filming={(g['id'],a['id']):a for g in read(ep/'filming.json')['content']['scenes'] for a in g['shots']}
def iterate():
 for key,scene in scenes.items():
  f=read(sh/scene['sheet']);v=f.get('variants',[f])[0];sid=f['id']
  for n,(a,b) in enumerate(zip(scene['shots'],v['shots'],strict=True)):
   yield key,scene,sid,n,a,b,f,v
if __name__=='__main__':
 print('metadata',collections.Counter((scene['part'],bool(b.get('board')),bool(b.get('used'))) for key,scene,sid,n,a,b,f,v in iterate()))
 print('backdrop',collections.Counter((scene['part'],any(assets[r['id']]['category']=='背景' for r in a['references'])) for key,scene,sid,n,a,b,f,v in iterate()))
 print('missing',[(key,a['id'],b['title']) for key,sc,sid,n,a,b,f,v in iterate() if a['unresolved']])
 print('sources',collections.Counter(b.get('board',{}).get('media') for key,scene,sid,n,a,b,f,v in iterate()))
 print('meta',[(key,str(f['media'][b['board']['media']])[:365],str(b['board'])[:155]) for key,scene,sid,n,a,b,f,v in iterate() if n==0 and key in ('s45','s7','s32','s39','s74','s120')])
 print('bg titles',[(k,sc['title'],[(assets[x['id']]['title'],assets[x['id']]['path'].split('/')[-1]) for x in sc['shots'][0]['references']][:2]) for k,sc in scenes.items() if sc['part']=='ep04'])
 print('s44',[(q['id'],q['title'],q['characterPackages']) for q in scenes['s45']['shots']])
 print('max',max(len(a['characterPackages']) for sc in scenes.values() for a in sc['shots']))
 print('audio',[(str(p.relative_to(d))) for cid in ['c40','c72','c73'] for p in next((art/'characters').glob(cid+'_*')).rglob('*') if p.suffix in ('.mp3','.wav','.m4a')][:10])
 print('layouts', [str(p.relative_to(d)) for p in list(art.rglob('*.blend'))[:8]])
