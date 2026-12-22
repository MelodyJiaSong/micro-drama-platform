from boards import *
s=(p/'arc_v4_cast/index.html').read_text(encoding='utf8')
print(s[s.index('<article id="c34"'):].split('</article>')[0][-950:])
m=read(cc);print(card(m,'c35').get('audition'),card(m,'c35').get('screenTestAudio'))
for f in [sb,cc,nav,ep/'_internal/reference_use.json',pp]:
 body=f.read_text(encoding='utf8')
 for token in ('ZL10','ZL60','c34_'):
  u=body.find(token)
  if u>=0:print(f.name,body[u-36:u+120])
flat=[f for n in range(1,11)for it in read(old(n)/'audio_preview.json')['items']for f in it['frames']]
for k in chosen[92:]:print(k,[j for j,t in enumerate(flat) if t['image']==flat[k]['image']],Path(flat[k]['image']).name,Path(rows[k]['orig']or '').name)
print('unchanged?',[(i,sha(old(i)/'audio_preview.json')==x['manifest'])for i,x in enumerate(read(prev/'release.json')['episodes'],1)])
print('shots',list(read(sb)),list(read(sb)['scenes'][0]['shots'][0]))
print('st',str([x for x in read(sb)['scenes'] if x['id']=='s40'][0]['shots'][10])[:480])
print('refs',list(read(ep/'_internal/reference_use.json')))

