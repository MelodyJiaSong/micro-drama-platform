from cast_compare import *
rows=[(chosen,'original','X48 · 你选的原照',555,319,480,1122),
 (look,'variant','X48 B · 眼神调整',555,319,480,1122),
 (neutral,'face','B 版正脸 · 拍摄用图',597,548,730,1122),
 (out/'inn-smile.png','smile','01:36.50 · 客栈笑容',492,276,435,1280),
 (shot(26),'flight','00:10.12 · 御剑',832,278,738,1280),
 (shot(4),'wake','00:47.29 · 梦醒',382,249,228,1280)]
def pixels(f,n,t,x,y,w,sw):
 return f'<div id="{n}" style="width:380px;height:350px;position:relative;overflow:hidden"><img src="{media(f)}" style="width:{sw/w*380}px;position:absolute;top:{149-y/w*380}px;left:{190-x/w*380}px"></div>'
def render():
 with sync_playwright() as pw:
  p=page(pw)
  grid=''.join('<section>'+pixels(*row)+'<div style="padding:11px 12px 14px;font-size:18px;font-weight:500;font-family:Microsoft YaHei UI,Microsoft YaHei,DengXian,sans-serif">'+row[2]+'</div></section>'for row in rows)
  capture(p,f'<main style="display:grid;grid-template-columns:repeat(3,380px);gap:0 10px;width:1180px;background:#1e2224;padding:10px 10px 0">{grid}</main>','X48-S1.png')
  for f,n,*_ in rows:p.locator('#'+n).screenshot(path=str(out/(n+'.png')))
  p.context.browser.close()
def audit():
 recs={}
 d=read(work/'scope.json');dec=read(actor/'decision.json')
 assert sha(chosen)==read(actor.parent/'decision.json')['reference']
 assert sha(neutral)==dec['identity'] and sha(turn)==dec['sheet']
 for f in sorted((work/'ledger').glob("*.json")):
  l=read(f);key=l['key'];packdir=pack(key);man=read(packdir/'manifest.json')
  g=read((root/l['path']).parent/'generation.json')
  assert g['submit_id']==l['sid'] and l['prompt']==g['prompt_sha256']
  assert [sha(packdir/t['upload']) for t in man['refs']]==d['packs'][key]['uploads']
  assert all(i['sha256']==j['sha256'] for i,j in zip(g['refs'],man['refs'],strict=True))
  refs=[i['sha256']for i in g['refs'] if i['kind']=='image']
  assert not set(refs).intersection([sha(chosen),sha(look)])
  assert {sha(turn),sha(neutral)}.issubset(set(refs))if key!='ep1_s1_st24' else len(refs)==1
  recs[key]=[r['key'] for r in g['refs'] if r['kind']=='image']
 save(out/'comparison.json',dict(when=stamp(),use='review-only',movie=read(film/'preview.json')['sha256'],images=[dict(file=rel(f),hash=sha(f),name=t,view=n)for f,n,t,*_ in rows],shots=recs))
if __name__=='__main__':
 audit()
 render()
